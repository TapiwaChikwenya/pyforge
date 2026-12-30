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

MAX_META_KEYS = 16
MAX_META_KEY_CHARS = 40
MAX_META_VALUE_CHARS = 200
MAX_META_JSON_CHARS = 2048


def sanitize_meta(meta: dict[str, Any] | None) -> dict[str, Any]:
    """Keep analytics meta small and JSON-safe so one event cannot fill the disk."""
    if not isinstance(meta, dict):
        return {}
    cleaned: dict[str, Any] = {}
    for index, (raw_key, raw_value) in enumerate(meta.items()):
        if index >= MAX_META_KEYS:
            break
        key = str(raw_key)[:MAX_META_KEY_CHARS]
        if isinstance(raw_value, bool) or raw_value is None:
            cleaned[key] = raw_value
        elif isinstance(raw_value, (int, float)):
            cleaned[key] = raw_value
        else:
            cleaned[key] = str(raw_value)[:MAX_META_VALUE_CHARS]
    encoded = json.dumps(cleaned, default=str)
    if len(encoded) > MAX_META_JSON_CHARS:
        return {"truncated": True}
    return cleaned


class AnalyticsStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path(__file__).parent / "data" / "analytics.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def _read(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            log.warning("corrupt analytics file — resetting")
            return []

    def _write(self, rows: list[dict[str, Any]]) -> None:
        self.path.write_text(json.dumps(rows[-5000:], indent=2), encoding="utf-8")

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
            "meta": sanitize_meta(meta),
        }
        with self._lock:
            rows = self._read()
            rows.append(row)
            self._write(rows)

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
