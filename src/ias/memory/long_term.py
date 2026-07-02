"""长期记忆：用户习惯 / 编码规范 / 常见 Bug，SQLite KV 存储。"""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from ias.core.utils import now_iso


class LongTermMemory:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def save(self, namespace: str, key: str, value: dict[str, Any]) -> None:
        self._conn.execute(
            "INSERT OR REPLACE INTO long_term_memory (namespace, key, value, updated_at) "
            "VALUES (?, ?, ?, ?)",
            (namespace, key, json.dumps(value, ensure_ascii=False), now_iso()),
        )
        self._conn.commit()

    def load(self, namespace: str, key: str) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT value FROM long_term_memory WHERE namespace=? AND key=?",
            (namespace, key),
        ).fetchone()
        return json.loads(row["value"]) if row else None

    def list_keys(self, namespace: str) -> list[str]:
        rows = self._conn.execute(
            "SELECT key FROM long_term_memory WHERE namespace=? ORDER BY key",
            (namespace,),
        ).fetchall()
        return [r["key"] for r in rows]
