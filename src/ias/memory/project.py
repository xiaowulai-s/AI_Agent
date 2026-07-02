"""项目记忆：产物索引 + 历史快照，支持 rollback。SQLite 后端。"""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from ias.core.utils import now_iso


class ProjectMemory:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def add_artifact(self, project_name: str, path: str, kind: str = "file") -> None:
        self._conn.execute(
            "INSERT INTO project_artifacts "
            "(project_name, path, kind, created_at) VALUES (?, ?, ?, ?)",
            (project_name, path, kind, now_iso()),
        )
        self._conn.commit()

    def list_artifacts(self, project_name: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT path, kind, created_at FROM project_artifacts "
            "WHERE project_name=? ORDER BY id",
            (project_name,),
        ).fetchall()
        return [dict(r) for r in rows]

    def save_snapshot(self, project_name: str, manifest: dict[str, Any]) -> int:
        revision = self._next_revision(project_name)
        self._conn.execute(
            "INSERT INTO project_snapshots (project_name, revision, manifest, created_at) "
            "VALUES (?, ?, ?, ?)",
            (
                project_name,
                revision,
                json.dumps(manifest, ensure_ascii=False),
                now_iso(),
            ),
        )
        self._conn.commit()
        return revision

    def load_snapshot(self, project_name: str, revision: int) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT manifest FROM project_snapshots WHERE project_name=? AND revision=?",
            (project_name, revision),
        ).fetchone()
        return json.loads(row["manifest"]) if row else None

    def list_snapshots(self, project_name: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT revision, created_at FROM project_snapshots "
            "WHERE project_name=? ORDER BY revision",
            (project_name,),
        ).fetchall()
        return [dict(r) for r in rows]

    def _next_revision(self, project_name: str) -> int:
        row = self._conn.execute(
            "SELECT MAX(revision) AS r FROM project_snapshots WHERE project_name=?",
            (project_name,),
        ).fetchone()
        return (row["r"] or 0) + 1
