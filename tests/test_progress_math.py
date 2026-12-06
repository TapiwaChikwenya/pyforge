"""Browser progress math used by the anonymous hosted dashboard."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MATH = ROOT / "app" / "static" / "progress_math.js"


def test_overlay_and_resume_title():
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    script = r"""
const m = require(process.argv[1]);
const curr = {
  projects: [{
    id: "p1",
    exercise_ids: ["a", "b"],
    exercises_total: 2,
    milestones_total: 1,
    exercise_titles: { a: "Alpha" },
  }],
  stats: { pct: 0, exercises_done: 0, exercises_total: 0 },
};
const out = m.overlayAnonymousCurriculum(curr, { exercises: { a: true }, milestones: { p1: [0] } });
if (out.stats.exercises_done !== 1) process.exit(2);
if (out.stats.milestones_done !== 1) process.exit(3);
if (out.stats.pct !== 67) process.exit(4);
if (out.projects[0].exercises_done !== 1) process.exit(5);
if (m.resumeExerciseTitle(out.projects[0], "a") !== "Alpha") process.exit(6);
if (m.resumeExerciseTitle({ exercises: [{ id: "z", title: "Zed" }] }, "z") !== "Zed") process.exit(7);
"""
    result = subprocess.run(
        [node, "-e", script, str(MATH)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr or result.stdout


def test_exercise_harness_import_does_not_exit():
    import importlib.util

    path = Path(__file__).parent / "test_exercises.py"
    spec = importlib.util.spec_from_file_location("exercise_harness_import_check", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert callable(module.main)
