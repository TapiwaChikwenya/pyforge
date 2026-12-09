"""Whitelist known progress keys so merge/write endpoints cannot pollute storage."""

from __future__ import annotations

from typing import Any

from curriculum import PROJECTS, PROJECTS_BY_ID

KNOWN_EXERCISE_IDS: frozenset[str] = frozenset(
    e["id"] for p in PROJECTS for e in p["exercises"]
)


def known_milestone_key(project_id: str, index: int) -> bool:
    p = PROJECTS_BY_ID.get(project_id)
    if not p:
        return False
    return 0 <= index < len(p["milestones"])


def _milestone_index(value: Any) -> int | None:
    """Accept an integer index. Reject coercions that mark the wrong step.

    ``int(True)`` is ``1`` and ``int(1.5)`` truncates, so booleans and
    non-integral floats are dropped. A string element is dropped too. The
    caller also refuses a string in place of the list, which used to turn
    ``"10"`` into indexes 1 and 0. An integral float such as ``1.0`` is kept.
    """
    if isinstance(value, bool) or isinstance(value, str):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return None


def sanitize_progress(progress: dict[str, Any] | None) -> dict[str, Any]:
    """Keep only known exercise ids and valid milestone indices."""
    progress = progress or {}
    exercises_in = progress.get("exercises") or {}
    milestones_in = progress.get("milestones") or {}

    exercises = {
        eid: True
        for eid, val in exercises_in.items()
        if eid in KNOWN_EXERCISE_IDS and val
    }

    milestones: dict[str, list[int]] = {}
    if isinstance(milestones_in, dict):
        for pid, idxs in milestones_in.items():
            if pid not in PROJECTS_BY_ID or not isinstance(idxs, list):
                continue
            clean: list[int] = []
            for i in idxs:
                ii = _milestone_index(i)
                if ii is not None and known_milestone_key(pid, ii):
                    clean.append(ii)
            if clean:
                milestones[pid] = sorted(set(clean))

    return {"exercises": exercises, "milestones": milestones}
