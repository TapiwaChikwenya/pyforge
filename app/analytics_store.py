"""Lightweight learning analytics — friction / drop-off signals."""

from __future__ import annotations

import json
import logging
import threading
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import config

log = logging.getLogger("pyforge.analytics")

ALLOWED_EVENTS = frozenset({
    "exercise_open", "exercise_run", "exercise_fail", "exercise_pass",
    "project_open", "onboarding_start", "onboarding_complete",
    "review_open", "review_complete", "portfolio_export",
    "mentor_unlock", "solution_view",
})

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows local fallback
    fcntl = None  # type: ignore[assignment]


class AnalyticsStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path(__file__).parent / "data" / "analytics.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()

    def _read_unlocked(self, raw: str) -> list[dict[str, Any]]:
        if not raw.strip():
            return []
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            log.warning("corrupt analytics file — resetting")
            return []
        return data if isinstance(data, list) else []

    def _with_file(self, writer: bool):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        mode = "a+" if writer or not self.path.exists() else "r"
        handle = open(self.path, mode, encoding="utf-8")
        if fcntl is not None:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX if writer else fcntl.LOCK_SH)
        return handle

    def _read(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        with self._with_file(writer=False) as handle:
            handle.seek(0)
            return self._read_unlocked(handle.read())

    def _write_unlocked(self, handle, rows: list[dict[str, Any]]) -> None:
        handle.seek(0)
        handle.truncate()
        handle.write(json.dumps(rows[-5000:], indent=2))
        handle.flush()

    def record(
        self,
        event: str,
        *,
        exercise_id: str | None = None,
        project_id: str | None = None,
        user_id: int | None = None,
        meta: dict[str, Any] | None = None,
    ) -> None:
        if event not in ALLOWED_EVENTS:
            raise ValueError(f"unknown event: {event}")
        row = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "exercise_id": exercise_id,
            "project_id": project_id,
            "user_id": user_id,
            "meta": meta or {},
        }
        with self._lock:
            with self._with_file(writer=True) as handle:
                handle.seek(0)
                rows = self._read_unlocked(handle.read())
                rows.append(row)
                self._write_unlocked(handle, rows)

    def friction_report(self, limit: int = 10) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._read()
        opens: dict[str, int] = defaultdict(int)
        fails: dict[str, int] = defaultdict(int)
        passes: dict[str, int] = defaultdict(int)
        for r in rows:
            eid = r.get("exercise_id")
            if not eid:
                continue
            if r["event"] == "exercise_open":
                opens[eid] += 1
            elif r["event"] == "exercise_fail":
                fails[eid] += 1
            elif r["event"] == "exercise_pass":
                passes[eid] += 1
        scored = []
        for eid in set(opens) | set(fails) | set(passes):
            o, f, p = opens[eid], fails[eid], passes[eid]
            # Drop-off: attempts that fail without a corresponding pass weight.
            drop = max(0, f - p) + max(0, o - p - f)
            if o + f + p == 0:
                continue
            fail_rate = f / max(1, f + p)
            scored.append({
                "exercise_id": eid,
                "opens": o,
                "fails": f,
                "passes": p,
                "fail_rate": round(fail_rate, 3),
                "drop_score": drop + f,
            })
        scored.sort(key=lambda x: (-x["drop_score"], -x["fail_rate"]))
        return scored[:limit]


_store: AnalyticsStore | None = None


def get_analytics() -> AnalyticsStore:
    global _store
    if _store is None:
        _store = AnalyticsStore()
    return _store
