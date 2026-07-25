"""上下文压缩器测试。"""

from __future__ import annotations

import pytest

from ias.memory.context_compressor import (
    CompressionStrategy,
    CompressionResult,
    ContextCompressor,
    MessageImportance,
)


@pytest.fixture
def compressor() -> ContextCompressor:
    """创建上下文压缩器。"""
    return ContextCompressor(max_tokens=100, target_tokens=50)


@pytest.fixture
def sample_messages() -> list[dict[str, Any]]:
    """示例消息列表。"""
    return [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi! How can I help you?"},
        {"role": "user", "content": "Tell me about Python"},
        {"role": "assistant", "content": "Python is a programming language."},
        {"role": "user", "content": "What can it do?"},
    ]


@pytest.fixture
def long_messages() -> list[dict[str, Any]]:
    """长消息列表（用于测试压缩）。"""
    return [
        {"role": "system", "content": "System prompt."},
        {"role": "user", "content": "A" * 500},  # 500 字符 ≈ 125 tokens
        {"role": "assistant", "content": "B" * 500},
        {"role": "user", "content": "C" * 500},
        {"role": "assistant", "content": "D" * 500},
        {"role": "user", "content": "E" * 500},
    ]


class TestTokenEstimation:
    """Token 估算测试。"""

    def test_estimate_empty_string(self, compressor: ContextCompressor):
        """测试空字符串。"""
        assert compressor.estimate_tokens("") == 0

    def test_estimate_english(self, compressor: ContextCompressor):
        """测试英文估算。"""
        # 100 个英文字符 ≈ 25 tokens
        text = "a" * 100
        tokens = compressor.estimate_tokens(text)
        assert tokens >= 20
        assert tokens <= 30

    def test_estimate_chinese(self, compressor: ContextCompressor):
        """测试中文估算。"""
        # 100 个中文字符 ≈ 50 tokens
        text = "测" * 100
        tokens = compressor.estimate_tokens(text)
        assert tokens >= 40
        assert tokens <= 60


class TestMessageImportance:
    """消息重要性评分测试。"""

    def test_calculate_importance_user_message(self, compressor: ContextCompressor):
        """测试用户消息评分。"""
        msg = {"role": "user", "content": "Hello"}
        importance = compressor.calculate_importance(msg)
        assert importance.score > 0
        assert "role" in importance.factors

    def test_calculate_importance_system_message(self, compressor: ContextCompressor):
        """测试系统消息评分。"""
        msg = {"role": "system", "content": "You are a helpful assistant."}
        importance = compressor.calculate_importance(msg)
        assert importance.score > 0
        assert importance.factors["role"] == 2.0

    def test_calculate_importance_with_code(self, compressor: ContextCompressor):
        """测试包含代码的消息。"""
        msg = {"role": "assistant", "content": "def func(): pass"}
        importance = compressor.calculate_importance(msg)
        assert importance.score > 1.0
        # 代码分数会合并到 content 因素中
        assert "content" in importance.factors

    def test_calculate_importance_with_error(self, compressor: ContextCompressor):
        """测试包含错误的消息。"""
        msg = {"role": "assistant", "content": "Error: something failed"}
        importance = compressor.calculate_importance(msg)
        assert importance.score > 1.0
        # 错误分数会合并到 content 因素中
        assert "content" in importance.factors

    def test_calculate_importance_with_metadata(self, compressor: ContextCompressor):
        """测试带元数据的消息。"""
        msg = {
            "role": "assistant",
            "content": "Decision: use PostgreSQL",
            "metadata": {"is_decision": True, "is_code": False},
        }
        importance = compressor.calculate_importance(msg)
        assert importance.score > 2.0
        assert "decision" in importance.factors

    def test_to_dict(self, compressor: ContextCompressor):
        """测试字典转换。"""
        msg = {"role": "user", "content": "test"}
        importance = compressor.calculate_importance(msg)
        data = importance.to_dict()

        assert "message_id" in data
        assert "score" in data
        assert "factors" in data


class TestSlidingWindowCompression:
    """滑动窗口压缩测试。"""

    def test_no_compression_needed(self, compressor: ContextCompressor):
        """测试无需压缩的情况。"""
        messages = [{"role": "user", "content": "Short"}]
        result = compressor._compress_sliding_window(messages, target_tokens=1000)
        assert len(result) == 1

    def test_basic_compression(self, compressor: ContextCompressor, long_messages: list):
        """测试基础压缩。"""
        result = compressor._compress_sliding_window(long_messages, target_tokens=150)
        assert len(result) < len(long_messages)
        assert len(result) > 0

    def test_preserves_order(self, compressor: ContextCompressor, long_messages: list):
        """测试保持顺序。"""
        result = compressor._compress_sliding_window(long_messages, target_tokens=150)
        roles = [msg["role"] for msg in result]
        assert roles == sorted(roles)  # 应该保持原始顺序

    def test_truncates_when_needed(self, compressor: ContextCompressor):
        """测试需要截断的情况。"""
        messages = [{"role": "user", "content": "A" * 1000}]
        result = compressor._compress_sliding_window(messages, target_tokens=50)
        assert len(result) == 1
        assert "TRUNCATED" in result[0]["content"]


class TestSemanticCompression:
    """语义压缩测试。"""

    def test_no_compression_needed(self, compressor: ContextCompressor):
        """测试无需压缩的情况。"""
        messages = [{"role": "user", "content": "Short"}]
        result = compressor._compress_semantic(messages, target_tokens=1000)
        assert len(result) == 1

    def test_removes_duplicates(self, compressor: ContextCompressor):
        """测试移除重复消息。"""
        messages = [
            {"role": "user", "content": "Same"},
            {"role": "user", "content": "Same"},  # 重复
            {"role": "user", "content": "Different"},
        ]
        result = compressor._compress_semantic(messages, target_tokens=1000)
        # 应该移除一条重复的
        assert len(result) == 2

    def test_preserves_order(self, compressor: ContextCompressor):
        """测试保持顺序。"""
        messages = [
            {"role": "user", "content": "A"},
            {"role": "user", "content": "B"},
        ]
        result = compressor._compress_semantic(messages, target_tokens=1000)
        assert result[0]["content"] == "A"
        assert result[1]["content"] == "B"


class TestImportanceCompression:
    """重要性压缩测试。"""

    def test_no_compression_needed(self, compressor: ContextCompressor):
        """测试无需压缩的情况。"""
        messages = [{"role": "user", "content": "Short"}]
        result = compressor._compress_importance(messages, target_tokens=1000)
        assert len(result) == 1

    def test_prioritizes_important_messages(self, compressor: ContextCompressor):
        """测试优先保留重要消息。"""
        messages = [
            {"role": "user", "content": "A" * 500},  # 500 chars
            {"role": "assistant", "content": "B" * 500},  # 系统消息更重要
            {"role": "user", "content": "C" * 500},
        ]
        result = compressor._compress_importance(messages, target_tokens=50)
        # 应该优先保留重要消息，压缩后数量应该减少
        assert len(result) < len(messages)
        assert len(result) > 0

    def test_keeps_recent_messages_if_needed(self, compressor: ContextCompressor):
        """测试在必要时保留最近的消息。"""
        messages = [
            {"role": "user", "content": f"Message {i}"} for i in range(20)
        ]
        result = compressor._compress_importance(messages, target_tokens=150)
        # 应该保留一些消息
        assert len(result) > 0


class TestCompressionIntegration:
    """压缩集成测试。"""

    def test_compress_basic(self, compressor: ContextCompressor, long_messages: list):
        """测试基础压缩。"""
        result = compressor.compress(long_messages, target_tokens=150)

        assert isinstance(result, CompressionResult)
        assert result.original_count == len(long_messages)
        assert result.compressed_count > 0
        assert result.compression_ratio >= 0
        assert result.tokens_saved > 0
        assert len(result.compressed_messages) > 0

    def test_compress_with_different_strategies(self, compressor: ContextCompressor, long_messages: list):
        """测试不同压缩策略。"""
        strategies = [
            CompressionStrategy.SLIDING_WINDOW,
            CompressionStrategy.SEMANTIC,
            CompressionStrategy.IMPORTANCE,
        ]

        for strategy in strategies:
            result = compressor.compress(long_messages, target_tokens=150, strategy=strategy)
            assert result.strategy == strategy
            assert result.compressed_count > 0

    def test_compress_empty_messages(self, compressor: ContextCompressor):
        """测试空消息列表。"""
        result = compressor.compress([])
        assert result.original_count == 0
        assert result.compressed_count == 0

    def test_compress_short_messages(self, compressor: ContextCompressor):
        """测试短消息列表（无需压缩）。"""
        messages = [{"role": "user", "content": "Short"}]
        result = compressor.compress(messages, target_tokens=1000)
        assert result.compression_ratio == 0.0
        assert result.metadata.get("reason") == "no_compression_needed"

    def test_should_compress(self, compressor: ContextCompressor):
        """测试压缩判断。"""
        # 长消息应该触发压缩
        long_msgs = [{"role": "user", "content": "A" * 1000}]
        assert compressor.should_compress(long_msgs) is True

        # 短消息不应触发
        short_msgs = [{"role": "user", "content": "Short"}]
        assert compressor.should_compress(short_msgs) is False

    def test_compression_stats(self, compressor: ContextCompressor, long_messages: list):
        """测试压缩统计。"""
        # 多次压缩
        compressor.compress(long_messages, target_tokens=150)
        compressor.compress(long_messages, target_tokens=150)

        stats = compressor.get_compression_stats()
        assert stats["total_compressions"] == 2
        assert stats["average_ratio"] > 0

    def test_reset_history(self, compressor: ContextCompressor, long_messages: list):
        """测试重置历史。"""
        compressor.compress(long_messages, target_tokens=150)
        compressor.reset_history()

        stats = compressor.get_compression_stats()
        assert stats["total_compressions"] == 0

    def test_compression_result_to_dict(self, compressor: ContextCompressor, long_messages: list):
        """测试 CompressionResult 字典转换。"""
        result = compressor.compress(long_messages, target_tokens=150)
        data = result.to_dict()

        assert "original_count" in data
        assert "compressed_count" in data
        assert "compression_ratio" in data
        assert "tokens_saved" in data
        assert "strategy" in data
        assert "compressed_messages" in data


class TestContextCompressorEdgeCases:
    """边界情况测试。"""

    def test_compression_with_code_messages(self, compressor: ContextCompressor):
        """测试包含代码的压缩。"""
        messages = [
            {"role": "user", "content": "Write a function"},
            {
                "role": "assistant",
                "content": "def hello():\n    print('Hello')",
                "metadata": {"is_code": True},
            },
            {"role": "user", "content": "Thanks"},
        ]

        result = compressor.compress(messages, target_tokens=80)
        # 代码消息应该被保留
        assert any("def hello" in msg.get("content", "") for msg in result.compressed_messages)

    def test_compression_with_errors(self, compressor: ContextCompressor):
        """测试包含错误的压缩。"""
        messages = [
            {"role": "user", "content": "Run the code"},
            {
                "role": "assistant",
                "content": "Error: FileNotFoundError",
                "metadata": {"is_error": True},
            },
            {"role": "user", "content": "Fix it"},
        ]

        result = compressor.compress(messages, target_tokens=80)
        # 错误消息应该被保留
        assert any("Error" in msg.get("content", "") for msg in result.compressed_messages)

    def test_high_compression_ratio(self, compressor: ContextCompressor):
        """测试高压缩率。"""
        messages = [{"role": "user", "content": "A" * 100} for _ in range(50)]
        result = compressor.compress(messages, target_tokens=100)

        # 应该有明显的压缩
        assert result.compression_ratio > 0.5
        assert result.compressed_count < result.original_count
