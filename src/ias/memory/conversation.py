"""对话存储系统 —— 持久化对话历史。

核心能力：
1. SQLite 存储对话历史
2. 会话管理（创建/切换/删除）
3. 上下文压缩（长对话）
4. 搜索历史对话
5. 智能压缩策略
"""

from __future__ import annotations

import json
import logging
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from ias.memory.context_compressor import CompressionStrategy, ContextCompressor

logger = logging.getLogger(__name__)


@dataclass
class Message:
    """对话消息。"""
    role: str  # "user" | "system" | "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ConversationSession:
    """对话会话。"""
    id: str
    title: str
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    message_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


class ConversationStore:
    """对话存储系统。

    使用 SQLite 存储对话历史，支持：
    - 创建/删除/列出会话
    - 添加消息
    - 加载会话历史
    - 搜索对话
    - 上下文压缩
    """

    def __init__(self, db_path: str | Path = "~/.ias/conversations.db"):
        # 支持内存数据库（用于测试）
        if db_path == ":memory:":
            self._db_path = None
            self._conn = sqlite3.connect(":memory:")
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON")
            self._init_schema()
        else:
            self._db_path = Path(db_path).expanduser().resolve()
            self._db_path.parent.mkdir(parents=True, exist_ok=True)
            self._conn: sqlite3.Connection | None = None
            self._init_database()

        # 初始化上下文压缩器
        self._compressor = ContextCompressor(
            max_tokens=8000,
            target_tokens=6000,
            strategy=CompressionStrategy.IMPORTANCE,
        )

    def _init_database(self):
        """初始化数据库 schema。"""
        if self._db_path is None:
            return

        self._conn = sqlite3.connect(str(self._db_path))
        self._conn.row_factory = sqlite3.Row
        self._init_schema()
        logger.info("Conversation database initialized: %s", self._db_path)

    def _init_schema(self):
        """初始化数据库 schema（在已有连接上）。"""
        if not self._conn:
            return

        # 启用外键约束
        self._conn.execute("PRAGMA foreign_keys = ON")

        # 会话表
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                message_count INTEGER DEFAULT 0,
                metadata TEXT DEFAULT '{}'
            )
        """)

        # 消息表
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                metadata TEXT DEFAULT '{}',
                FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
            )
        """)

        # 创建索引
        self._conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_session_id
            ON messages(session_id)
        """)
        self._conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_timestamp
            ON messages(timestamp)
        """)

        self._conn.commit()

    def create_session(self, title: str = "New Conversation") -> ConversationSession:
        """创建新会话。

        Args:
            title: 会话标题

        Returns:
            ConversationSession
        """
        import uuid
        session_id = str(uuid.uuid4())
        now = datetime.now().isoformat()

        self._conn.execute(
            "INSERT INTO sessions (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (session_id, title, now, now)
        )
        self._conn.commit()

        logger.info("Created session: %s - %s", session_id, title)
        return ConversationSession(
            id=session_id,
            title=title,
            created_at=datetime.fromisoformat(now),
            updated_at=datetime.fromisoformat(now),
        )

    def get_session(self, session_id: str) -> ConversationSession | None:
        """获取会话信息。

        Args:
            session_id: 会话 ID

        Returns:
            ConversationSession 或 None
        """
        cursor = self._conn.execute(
            "SELECT * FROM sessions WHERE id = ?",
            (session_id,)
        )
        row = cursor.fetchone()
        if row is None:
            return None

        return ConversationSession(
            id=row["id"],
            title=row["title"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
            message_count=row["message_count"],
            metadata=json.loads(row["metadata"]),
        )

    def list_sessions(self, limit: int = 50) -> list[ConversationSession]:
        """列出所有会话。

        Args:
            limit: 返回数量限制

        Returns:
            会话列表
        """
        cursor = self._conn.execute(
            "SELECT * FROM sessions ORDER BY updated_at DESC LIMIT ?",
            (limit,)
        )
        sessions = []
        for row in cursor:
            sessions.append(ConversationSession(
                id=row["id"],
                title=row["title"],
                created_at=datetime.fromisoformat(row["created_at"]),
                updated_at=datetime.fromisoformat(row["updated_at"]),
                message_count=row["message_count"],
                metadata=json.loads(row["metadata"]),
            ))
        return sessions

    def delete_session(self, session_id: str) -> bool:
        """删除会话。

        Args:
            session_id: 会话 ID

        Returns:
            是否成功
        """
        cursor = self._conn.execute(
            "DELETE FROM sessions WHERE id = ?",
            (session_id,)
        )
        self._conn.commit()
        deleted = cursor.rowcount > 0
        if deleted:
            logger.info("Deleted session: %s", session_id)
        return deleted

    def add_message(self, session_id: str, message: Message) -> int:
        """添加消息到会话。

        Args:
            session_id: 会话 ID
            message: 消息

        Returns:
            消息 ID
        """
        # 插入消息
        cursor = self._conn.execute(
            """INSERT INTO messages (session_id, role, content, timestamp, metadata)
               VALUES (?, ?, ?, ?, ?)""",
            (
                session_id,
                message.role,
                message.content,
                message.timestamp.isoformat(),
                json.dumps(message.metadata),
            )
        )
        message_id = cursor.lastrowid

        # 更新会话
        now = datetime.now().isoformat()
        self._conn.execute(
            """UPDATE sessions
               SET updated_at = ?, message_count = message_count + 1
               WHERE id = ?""",
            (now, session_id)
        )
        self._conn.commit()

        logger.debug("Added message to session %s: %s", session_id, message.role)
        return message_id

    def get_messages(
        self,
        session_id: str,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[Message]:
        """获取会话消息列表。

        Args:
            session_id: 会话 ID
            limit: 数量限制
            offset: 偏移量

        Returns:
            消息列表
        """
        query = "SELECT * FROM messages WHERE session_id = ? ORDER BY timestamp ASC"
        params = [session_id]

        if limit:
            query += " LIMIT ? OFFSET ?"
            params.extend([limit, offset])

        cursor = self._conn.execute(query, params)
        messages = []
        for row in cursor:
            messages.append(Message(
                role=row["role"],
                content=row["content"],
                timestamp=datetime.fromisoformat(row["timestamp"]),
                metadata=json.loads(row["metadata"]),
            ))
        return messages

    def get_conversation_context(
        self,
        session_id: str,
        max_messages: int = 20,
    ) -> list[dict[str, str]]:
        """获取对话上下文（LLM 格式）。

        Args:
            session_id: 会话 ID
            max_messages: 最大消息数

        Returns:
            消息列表 [{"role": "...", "content": "..."}]
        """
        messages = self.get_messages(session_id, limit=max_messages)
        return [{"role": m.role, "content": m.content} for m in messages]

    def search_sessions(self, query: str) -> list[tuple[ConversationSession, list[Message]]]:
        """搜索会话（按标题或内容）。

        Args:
            query: 搜索关键词

        Returns:
            [(session, [messages])]
        """
        # 搜索会话标题
        cursor = self._conn.execute(
            "SELECT * FROM sessions WHERE title LIKE ? ORDER BY updated_at DESC",
            (f"%{query}%",)
        )
        results = []

        for row in cursor:
            session = ConversationSession(
                id=row["id"],
                title=row["title"],
                created_at=datetime.fromisoformat(row["created_at"]),
                updated_at=datetime.fromisoformat(row["updated_at"]),
                message_count=row["message_count"],
                metadata=json.loads(row["metadata"]),
            )

            # 获取该会话的消息
            messages = self.get_messages(session.id, limit=10)
            results.append((session, messages))

        return results

    def compress_session(self, session_id: str, keep_recent: int = 10) -> int:
        """压缩会话（删除旧消息，保留最近的）。

        Args:
            session_id: 会话 ID
            keep_recent: 保留最近的消息数

        Returns:
            删除的消息数
        """
        # 获取消息总数
        cursor = self._conn.execute(
            "SELECT COUNT(*) as count FROM messages WHERE session_id = ?",
            (session_id,)
        )
        total = cursor.fetchone()["count"]

        if total <= keep_recent:
            return 0

        # 计算要删除的消息
        to_delete = total - keep_recent
        cursor = self._conn.execute(
            """SELECT id FROM messages
               WHERE session_id = ?
               ORDER BY timestamp ASC
               LIMIT ?""",
            (session_id, to_delete)
        )
        ids_to_delete = [row["id"] for row in cursor]

        # 删除旧消息
        placeholders = ",".join("?" * len(ids_to_delete))
        self._conn.execute(
            f"DELETE FROM messages WHERE id IN ({placeholders})",
            ids_to_delete
        )

        # 更新会话消息计数
        self._conn.execute(
            """UPDATE sessions
               SET message_count = ?
               WHERE id = ?""",
            (keep_recent, session_id)
        )
        self._conn.commit()

        logger.info("Compressed session %s: removed %d messages", session_id, to_delete)
        return to_delete

    def clear_old_sessions(self, days: int = 30) -> int:
        """清理旧的会话（超过指定天数）。

        Args:
            days: 天数阈值

        Returns:
            删除的会话数
        """
        from datetime import timedelta
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()

        cursor = self._conn.execute(
            "DELETE FROM sessions WHERE updated_at < ?",
            (cutoff,)
        )
        self._conn.commit()

        deleted = cursor.rowcount
        logger.info("Cleared %d old sessions (older than %d days)", deleted, days)
        return deleted

    def close(self):
        """关闭数据库连接。"""
        if self._conn:
            self._conn.close()
            self._conn = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
