"""Postgres migrations take one advisory lock around the apply loop."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

from migrations import MIGRATION_LOCK_ID, apply_migrations  # noqa: E402


class _Cursor:
    def __init__(self, conn: "_Conn") -> None:
        self.conn = conn

    def execute(self, sql: str, params=None) -> None:
        self.conn.statements.append(sql)

    def fetchall(self):
        return []

    def __enter__(self) -> "_Cursor":
        return self

    def __exit__(self, *args) -> bool:
        return False


class _Conn:
    def __init__(self) -> None:
        self.statements: list[str] = []

    def cursor(self) -> _Cursor:
        return _Cursor(self)

    def commit(self) -> None:
        self.statements.append("COMMIT")


def test_apply_migrations_locks_and_unlocks():
    conn = _Conn()
    applied = apply_migrations(conn)
    assert applied
    assert f"{MIGRATION_LOCK_ID}" not in conn.statements[0]
    assert "pg_advisory_lock" in conn.statements[0]
    assert "pg_advisory_unlock" in conn.statements[-1]
