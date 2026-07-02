"""CheckpointStore —— 断点恢复。

Executor 每节点成功后写 checkpoint；重启时跳过已完成节点。
"""

from __future__ import annotations

import json
import sqlite3

from ias.agents.base import AgentResult
from ias.core.utils import now_iso


class CheckpointStore:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def save(self, node_id: str, status: str, result: AgentResult) -> None:
        data = json.dumps(
            {"ok": result.ok, "data": result.data, "error": result.error},
            default=str,
            ensure_ascii=False,
        )
        self._conn.execute(
            "INSERT OR REPLACE INTO checkpoints (node_id, status, result, updated_at)"
            " VALUES (?, ?, ?, ?)",
            (node_id, status, data, now_iso()),
        )
        self._conn.commit()

    def load(self, node_id: str) -> AgentResult | None:
        row = self._conn.execute(
            "SELECT result FROM checkpoints WHERE node_id = ?", (node_id,)
        ).fetchone()
        if row is None:
            return None
        data = json.loads(row["result"])
        return AgentResult(ok=data["ok"], data=data["data"], error=data["error"])

    def is_done(self, node_id: str) -> bool:
        row = self._conn.execute(
            "SELECT status FROM checkpoints WHERE node_id = ?", (node_id,)
        ).fetchone()
        return row is not None and row["status"] == "done"

    def list_done(self) -> list[str]:
        rows = self._conn.execute(
            "SELECT node_id FROM checkpoints WHERE status = 'done'"
        ).fetchall()
        return [r["node_id"] for r in rows]

    def clear(self) -> None:
        self._conn.execute("DELETE FROM checkpoints")
        self._conn.commit()
