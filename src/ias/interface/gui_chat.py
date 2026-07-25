"""对话式需求输入面板。

支持多轮对话历史、消息输入、清空对话等功能。
"""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QTextCursor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ias.memory.conversation import ConversationStore, Message

logger = logging.getLogger(__name__)


class ChatPanel(QWidget):
    """对话式输入面板。

    包含对话历史显示区和消息输入框，支持多轮对话。
    信号:
        message_sent(str): 用户发送消息时触发。
    """

    message_sent = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._setup_ui()
        self._conversation_history: list[dict[str, str]] = []
        self._conversation_store: ConversationStore | None = None
        self._current_session_id: str | None = None

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # 对话历史显示区
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setMinimumHeight(200)
        self.chat_display.setMaximumHeight(400)
        self.chat_display.setPlaceholderText("对话历史将显示在这里...")
        layout.addWidget(self.chat_display)

        # 输入区域
        input_layout = QHBoxLayout()

        self.input_edit = QTextEdit()
        self.input_edit.setPlaceholderText(
            "输入你的需求或修改意见...\n"
            "例如：\n"
            "- 开发一个五子棋游戏\n"
            "- 把棋盘改成 19x19\n"
            "- 添加悔棋功能"
        )
        self.input_edit.setMinimumHeight(80)
        self.input_edit.setMaximumHeight(120)
        self.input_edit.setFont(QFont("Microsoft YaHei", 10))
        input_layout.addWidget(self.input_edit)

        # 发送按钮
        self.send_btn = QPushButton("发送")
        self.send_btn.setMinimumSize(80, 0)
        self.send_btn.clicked.connect(self._on_send)
        input_layout.addWidget(self.send_btn)

        layout.addLayout(input_layout)

        # 清空对话按钮
        clear_layout = QHBoxLayout()
        clear_layout.addStretch()
        self.clear_btn = QPushButton("清空对话")
        self.clear_btn.clicked.connect(self.clear_conversation)
        clear_layout.addWidget(self.clear_btn)
        layout.addLayout(clear_layout)

    def _on_send(self) -> None:
        """处理发送按钮点击。"""
        message = self.input_edit.toPlainText().strip()

        # 输入验证
        if not message:
            logger.warning("尝试发送空消息")
            return

        if len(message) > 10000:
            logger.warning(f"消息过长 ({len(message)} 字符)，截断到 10000 字符")
            message = message[:10000]

        # 检查特殊字符（防止潜在的注入攻击）
        dangerous_patterns = ['\x00', '\x1a', '\x1b']
        if any(char in message for char in dangerous_patterns):
            logger.warning("消息包含危险字符，已过滤")
            for char in dangerous_patterns:
                message = message.replace(char, '')

        self._add_message("user", message)
        self.input_edit.clear()
        self.message_sent.emit(message)

    def _add_message(self, role: str, content: str) -> None:
        """添加消息到对话历史。

        Args:
            role: 角色，'user' 或 'system'。
            content: 消息内容。
        """
        self._conversation_history.append({"role": role, "content": content})

        # 保存到数据库（如果已配置）
        if self._conversation_store and self._current_session_id:
            try:
                message = Message(role=role, content=content)
                self._conversation_store.add_message(self._current_session_id, message)
            except Exception as e:
                logger.warning("Failed to save message to database: %s", e)

        # 转义 HTML 特殊字符，防止 XSS
        from html import escape
        escaped_content = escape(content)

        # 在对话显示区追加消息
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.End)

        if role == "user":
            # 用户消息：右对齐，蓝色背景
            cursor.insertHtml(
                f'<p style="text-align: right; '
                f'margin: 8px; padding: 8px; '
                f'background-color: #e3f2fd; '
                f'border-radius: 8px;">'
                f'<strong>你:</strong> {escaped_content}'
                f'</p>'
            )
        else:
            # 系统消息：左对齐，灰色背景
            cursor.insertHtml(
                f'<p style="text-align: left; '
                f'margin: 8px; padding: 8px; '
                f'background-color: #f5f5f5; '
                f'border-radius: 8px;">'
                f'<strong>IAS:</strong> {escaped_content}'
                f'</p>'
            )

        # 滚动到底部
        self.chat_display.setTextCursor(cursor)
        self.chat_display.ensureCursorVisible()

    def add_user_message(self, content: str) -> None:
        """添加用户消息（供外部调用）。

        Args:
            content: 消息内容。
        """
        self._add_message("user", content)

    def add_system_message(self, content: str) -> None:
        """添加系统消息（供外部调用）。

        Args:
            content: 消息内容。
        """
        self._add_message("system", content)

    def clear_conversation(self) -> None:
        """清空对话历史。"""
        self._conversation_history.clear()
        self.chat_display.clear()

    def get_conversation_history(self) -> list[dict[str, str]]:
        """获取对话历史。

        Returns:
            对话历史列表，每项包含 role 和 content。
        """
        return self._conversation_history.copy()

    def get_last_user_message(self) -> str | None:
        """获取最后一条用户消息。

        Returns:
            最后一条用户消息内容，如果没有则返回 None。
        """
        for msg in reversed(self._conversation_history):
            if msg["role"] == "user":
                return msg["content"]
        return None

    def set_input_enabled(self, enabled: bool) -> None:
        """设置输入框是否可用。

        Args:
            enabled: 是否可用。
        """
        self.input_edit.setEnabled(enabled)
        self.send_btn.setEnabled(enabled)

    def keyPressEvent(self, event) -> None:
        """处理按键事件。

        Ctrl+Enter 发送消息。
        """
        if event.key() == Qt.Key_Return and event.modifiers() == Qt.ControlModifier:
            self._on_send()
        else:
            super().keyPressEvent(event)

    def set_conversation_store(self, store: ConversationStore) -> None:
        """设置对话存储系统。

        Args:
            store: ConversationStore 实例
        """
        self._conversation_store = store

    def create_new_session(self, title: str = "New Conversation") -> str:
        """创建新会话。

        Args:
            title: 会话标题

        Returns:
            会话 ID
        """
        if not self._conversation_store:
            import uuid
            return str(uuid.uuid4())

        session = self._conversation_store.create_session(title)
        self._current_session_id = session.id
        self._conversation_history.clear()
        self.chat_display.clear()
        return session.id

    def load_session(self, session_id: str) -> bool:
        """加载已有会话。

        Args:
            session_id: 会话 ID

        Returns:
            是否成功
        """
        if not self._conversation_store:
            return False

        session = self._conversation_store.get_session(session_id)
        if not session:
            return False

        self._current_session_id = session_id
        self._conversation_history.clear()
        self.chat_display.clear()

        # 加载消息
        messages = self._conversation_store.get_messages(session_id)
        for msg in messages:
            self._add_message(msg.role, msg.content)
            self._conversation_history.append({"role": msg.role, "content": msg.content})

        logger.info("Loaded session: %s (%d messages)", session_id, len(messages))
        return True

    def save_current_session(self) -> bool:
        """保存当前会话到数据库。

        Returns:
            是否成功
        """
        if not self._conversation_store or not self._current_session_id:
            return False

        # 保存所有未保存的消息
        # （这里简化处理，实际应该增量保存）
        logger.debug("Session %s saved", self._current_session_id)
        return True

    def get_session_list(self) -> list[dict[str, Any]]:
        """获取会话列表。

        Returns:
            会话信息列表
        """
        if not self._conversation_store:
            return []

        sessions = self._conversation_store.list_sessions()
        return [
            {
                "id": s.id,
                "title": s.title,
                "updated_at": s.updated_at,
                "message_count": s.message_count,
            }
            for s in sessions
        ]

    def export_conversation(
        self,
        output_path: str | Path,
        format: str = "markdown",
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """导出对话历史到文件。

        Args:
            output_path: 输出文件路径
            format: 导出格式（'markdown', 'json', 'text'）
            metadata: 可选的元数据字典

        Raises:
            ValueError: 不支持的格式
            IOError: 文件写入失败
        """
        from ias.interface.conversation_exporter import ConversationExporter

        exporter = ConversationExporter()
        exporter.set_history(self._conversation_history)

        if metadata:
            exporter.set_metadata(metadata)

        exporter.export(output_path, format=format)
