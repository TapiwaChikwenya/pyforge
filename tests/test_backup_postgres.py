"""Hosted Postgres backups must not keep a partial dump or use a host role."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "backup_postgres.sh"


def _run(tmp_path: Path, docker_body: str, *, retain: str = "14") -> subprocess.CompletedProcess[str]:
    bindir = tmp_path / "bin"
    bindir.mkdir()
    docker = bindir / "docker"
    docker.write_text(docker_body, encoding="utf-8")
    docker.chmod(0o755)
    env = os.environ.copy()
    env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
    env["APP_DIR"] = str(tmp_path)
    env["BACKUP_DIR"] = str(tmp_path / "backups")
    env["RETAIN_DAYS"] = retain
    env["POSTGRES_USER"] = "host-user-must-not-appear"
    env["DOCKER_LOG"] = str(tmp_path / "docker.log")
    return subprocess.run(
        ["bash", str(SCRIPT)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_failed_dump_discards_the_partial_file(tmp_path: Path):
    completed = _run(
        tmp_path,
        """#!/bin/sh
printf '%s\\n' "$*" >> "$DOCKER_LOG"
echo 'partial sql' 
exit 1
""",
    )
    assert completed.returncode != 0
    backups = tmp_path / "backups"
    assert list(backups.glob("pyforge-*.sql.gz")) == []
    assert list(backups.glob("*.partial")) == []
    log = (tmp_path / "docker.log").read_text(encoding="utf-8")
    assert 'pg_dump -U "$POSTGRES_USER"' in log
    assert "host-user-must-not-appear" not in log


def test_successful_dump_is_gzip_and_promoted(tmp_path: Path):
    completed = _run(
        tmp_path,
        """#!/bin/sh
printf '%s\\n' "$*" >> "$DOCKER_LOG"
printf 'CREATE TABLE ok(id int);\\n'
exit 0
""",
    )
    assert completed.returncode == 0, completed.stderr
    files = list((tmp_path / "backups").glob("pyforge-*.sql.gz"))
    assert len(files) == 1
    assert list((tmp_path / "backups").glob("*.partial")) == []
    checked = subprocess.run(["gzip", "-t", str(files[0])], check=False)
    assert checked.returncode == 0


def test_retain_days_must_be_an_integer(tmp_path: Path):
    completed = _run(tmp_path, "#!/bin/sh\nexit 0\n", retain="14;rm")
    assert completed.returncode != 0
    assert "RETAIN_DAYS" in completed.stderr
