"""Local runner env is default-deny and does not inherit the host home."""

from __future__ import annotations

import os
import signal
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

from runner import _kill_process_group, run_exercise, sandbox_env  # noqa: E402


def test_sandbox_env_hides_host_home_and_secrets(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", "/home/student")
    monkeypatch.setenv("USERPROFILE", r"C:\Users\student")
    monkeypatch.setenv("USER", "student")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "secret-value")
    monkeypatch.setenv("MY_CUSTOM_VAR", "nope")
    monkeypatch.setenv("PATH", "/usr/bin")
    monkeypatch.setenv("SPARK_HOME", "/opt/spark")
    env = sandbox_env(str(tmp_path))
    assert env["HOME"] == str(tmp_path)
    assert env["USERPROFILE"] == str(tmp_path)
    assert env["TMPDIR"] == str(tmp_path)
    assert env["USER"] == "learner"
    assert env["PATH"] == "/usr/bin"
    assert env["SPARK_HOME"] == "/opt/spark"
    assert "AWS_SECRET_ACCESS_KEY" not in env
    assert "MY_CUSTOM_VAR" not in env
    assert all("secret-value" not in value for value in env.values())
    assert all("/home/student" not in value for value in env.values())


def test_run_exercise_home_is_the_work_directory(monkeypatch):
    monkeypatch.setenv("HOME", "/home/student")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "secret-value")
    result = run_exercise(
        "import os\nprint(os.environ.get('HOME', ''))\nprint(os.environ.get('AWS_SECRET_ACCESS_KEY', ''))\n",
        "",
    )
    assert result["passed"] is True
    lines = result["output"].splitlines()
    assert lines[0]
    assert lines[0] != "/home/student"
    assert "pyforge-ex-" in lines[0]
    assert "secret-value" not in result["output"]
    assert lines[1] == ""


def test_run_exercise_timeout_is_reported():
    result = run_exercise("import time\ntime.sleep(30)\n", "", timeout=1)
    assert result["timed_out"] is True
    assert result["passed"] is False
    assert "Timed out after 1s" in result["error"]


def test_timeout_kills_descendant_processes(tmp_path):
    """A timed-out exercise must not leave the JVM or other children running.

    The sandbox's process limit makes a fork inside ``run_exercise`` fail on a
    busy host, so this starts the same session shape the runner uses and calls
    the same killer the timeout path calls.
    """
    if os.name != "posix":
        pytest.skip("process groups are POSIX")
    import subprocess

    pidfile = tmp_path / "child.pid"
    script = (
        "import subprocess, sys, time\n"
        "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])\n"
        f"open({str(pidfile)!r}, 'w').write(str(p.pid))\n"
        "time.sleep(120)\n"
    )
    leader = subprocess.Popen(
        [sys.executable, "-c", script],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    child = 0
    try:
        deadline = time.time() + 3
        while not pidfile.exists() and time.time() < deadline:
            time.sleep(0.05)
        assert pidfile.exists()
        child = int(pidfile.read_text())
        _kill_process_group(leader)
        deadline = time.time() + 2
        while Path(f"/proc/{child}").exists() and time.time() < deadline:
            time.sleep(0.05)
        assert not Path(f"/proc/{child}").exists()
        assert not Path(f"/proc/{leader.pid}").exists()
    finally:
        for pid in (child, leader.pid):
            if pid and Path(f"/proc/{pid}").exists():
                os.kill(pid, signal.SIGKILL)
