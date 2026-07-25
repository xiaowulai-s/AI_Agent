"""ConversationStore 单元测试。"""

from __future__ import annotations

import pytest

from ias.memory.conversation import ConversationStore, Message


class TestConversationStore:
    """ConversationStore 测试套件。"""

    @pytest.fixture
    def store(self, tmp_path):
        """创建测试用的 ConversationStore。"""
        db_path = tmp_path / "test_conversations.db"
        return ConversationStore(db_path)

    def test_create_session(self, store):
        """测试创建会话。"""
        session = store.create_session("Test Session")
        assert session.id is not None
        assert session.title == "Test Session"
        assert session.message_count == 0

    def test_get_session(self, store):
        """测试获取会话。"""
        created = store.create_session("Test")
        retrieved = store.get_session(created.id)
        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.title == "Test"

    def test_get_nonexistent_session(self, store):
        """测试获取不存在的会话。"""
        result = store.get_session("nonexistent-id")
        assert result is None

    def test_list_sessions(self, store):
        """测试列出会话。"""
        store.create_session("Session 1")
        store.create_session("Session 2")
        store.create_session("Session 3")

        sessions = store.list_sessions()
        assert len(sessions) == 3
        # 按更新时间倒序
        assert sessions[0].updated_at >= sessions[1].updated_at

    def test_add_and_get_messages(self, store):
        """测试添加和获取消息。"""
        session = store.create_session("Test")

        msg1 = Message(role="user", content="Hello")
        msg2 = Message(role="assistant", content="Hi there!")

        store.add_message(session.id, msg1)
        store.add_message(session.id, msg2)

        messages = store.get_messages(session.id)
        assert len(messages) == 2
        assert messages[0].role == "user"
        assert messages[0].content == "Hello"
        assert messages[1].role == "assistant"
        assert messages[1].content == "Hi there!"

    def test_get_conversation_context(self, store):
        """测试获取对话上下文。"""
        session = store.create_session("Test")

        store.add_message(session.id, Message(role="user", content="Hello"))
        store.add_message(session.id, Message(role="assistant", content="Hi"))

        context = store.get_conversation_context(session.id)
        assert len(context) == 2
        assert context[0] == {"role": "user", "content": "Hello"}
        assert context[1] == {"role": "assistant", "content": "Hi"}

    def test_delete_session(self, store):
        """测试删除会话。"""
        session = store.create_session("To Delete")

        # 添加一些消息
        store.add_message(session.id, Message(role="user", content="test"))

        # 删除会话
        result = store.delete_session(session.id)
        assert result is True

        # 验证已删除
        assert store.get_session(session.id) is None
        messages = store.get_messages(session.id)
        assert len(messages) == 0

    def test_delete_nonexistent_session(self, store):
        """测试删除不存在的会话。"""
        result = store.delete_session("nonexistent-id")
        assert result is False

    def test_search_sessions(self, store):
        """测试搜索会话。"""
        store.create_session("Python Tutorial")
        store.create_session("JavaScript Guide")
        store.create_session("Python Advanced")

        results = store.search_sessions("Python")
        assert len(results) == 2  # Python Tutorial + Python Advanced

    def test_compress_session(self, store):
        """测试压缩会话。"""
        session = store.create_session("Test")

        # 添加 20 条消息
        for i in range(20):
            store.add_message(session.id, Message(role="user", content=f"Message {i}"))

        # 压缩到保留 10 条
        deleted = store.compress_session(session.id, keep_recent=10)
        assert deleted == 10

        # 验证剩余消息
        messages = store.get_messages(session.id)
        assert len(messages) == 10
        assert messages[0].content == "Message 10"
        assert messages[-1].content == "Message 19"

    def test_compress_session_not_needed(self, store):
        """测试不需要压缩的会话。"""
        session = store.create_session("Test")
        for i in range(5):
            store.add_message(session.id, Message(role="user", content=f"Message {i}"))

        deleted = store.compress_session(session.id, keep_recent=10)
        assert deleted == 0

    def test_context_manager(self, tmp_path):
        """测试上下文管理器。"""
        db_path = tmp_path / "test.db"

        with ConversationStore(db_path) as store:
            session = store.create_session("Test")
            store.add_message(session.id, Message(role="user", content="test"))

        # 连接应该已关闭，但数据应该存在
        new_store = ConversationStore(db_path)
        session = new_store.get_session(session.id)
        assert session is not None
        new_store.close()
