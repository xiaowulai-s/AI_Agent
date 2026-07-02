"""SQLite 连接与 schema 初始化。

Phase1 直接用 stdlib sqlite3，无需 ORM。schema 文件随包分发，首次连接时自动建表。
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

_SCHEMA_FILE = Path(__file__).resolve().parent / "schemas.sql"


def get_connection(db_path: str | Path) -> sqlite3.Connection:
    """打开/创建 SQLite 连接，自动建表。db_path 为 ':memory:' 时使用内存库。"""
    if str(db_path) != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    _init_schema(conn)
    return conn


def _init_schema(conn: sqlite3.Connection) -> None:
    schema = _SCHEMA_FILE.read_text(encoding="utf-8")
    conn.executescript(schema)
    conn.commit()
