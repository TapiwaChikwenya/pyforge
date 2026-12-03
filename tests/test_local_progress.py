"""Browser progress coercion. Runs the function copied from app/static/app.js."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
APP_JS = ROOT / "app" / "static" / "app.js"


def _browser_progress_source() -> str:
    text = APP_JS.read_text(encoding="utf-8")
    start = text.index("function coerceStoredProgress")
    end = text.index("/* Overlay anonymous progress")
    return text[start:end]


def test_string_false_is_not_a_pass_and_corrupt_storage_is_kept():
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    script = """
const store = new Map();
globalThis.window = {
  localStorage: {
    getItem(key) { return store.has(key) ? store.get(key) : null; },
    setItem(key, value) { store.set(key, String(value)); },
    removeItem(key) { store.delete(key); },
  },
};
""" + _browser_progress_source() + """
const clean = coerceStoredProgress({
  exercises: { a: true, b: "false", c: "true", d: 1, e: false },
  milestones: { p: [0, 1.5, -1, "2", 3] },
});
if (JSON.stringify(clean.exercises) !== JSON.stringify({ a: true })) {
  console.error("exercises", JSON.stringify(clean.exercises));
  process.exit(1);
}
if (JSON.stringify(clean.milestones.p) !== JSON.stringify([0, 3])) {
  console.error("milestones", JSON.stringify(clean.milestones));
  process.exit(1);
}
store.set("pyforge_progress_v1", "{");
const emptied = LocalProgress.read();
if (store.get("pyforge_progress_v1_corrupt") !== "{") {
  console.error("corrupt copy missing", [...store.keys()]);
  process.exit(1);
}
if (store.has("pyforge_progress_v1")) {
  console.error("bad json still in the live key");
  process.exit(1);
}
if (Object.keys(emptied.exercises).length !== 0) {
  console.error("corrupt read returned passes", emptied);
  process.exit(1);
}
"""
    completed = subprocess.run(
        [node, "-e", script],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr or completed.stdout
