"""上下文压缩器 —— 智能管理长对话上下文。

核心能力：
1. 多种压缩策略（滑动窗口、语义压缩、关键信息优先）
2. 重要性评分系统
3. 自动压缩触发
4. 压缩历史追踪
"""

from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class CompressionStrategy(Enum):
    """压缩策略。"""

    SLIDING_WINDOW = "sliding_window"  # 滑动窗口：保留最近N条
    SEMANTIC = "semantic"  # 语义压缩：合并相似内容
    IMPORTANCE = "importance"  # 关键信息优先：保留重要消息


@dataclass
class MessageImportance:
    """消息重要性评分。"""

    message_id: str
    score: float  # 0.0 - 10.0
    factors: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "message_id": self.message_id,
            "score": self.score,
            "factors": self.factors,
        }


@dataclass
class CompressionResult:
    """压缩结果。"""

    original_count: int
    compressed_count: int
    compression_ratio: float  # 压缩率（0-1）
    tokens_saved: int
    strategy: CompressionStrategy
    compressed_messages: list[dict[str, Any]]
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "original_count": self.original_count,
            "compressed_count": self.compressed_count,
            "compression_ratio": self.compression_ratio,
            "tokens_saved": self.tokens_saved,
            "strategy": self.strategy.value,
            "compressed_messages": self.compressed_messages,
            "metadata": self.metadata,
        }


class ContextCompressor:
    """上下文压缩器。

    智能压缩长对话，保留关键信息。

    使用方式：
        compressor = ContextCompressor()
        result = compressor.compress(messages, target_tokens=8000)
        compressed_messages = result.compressed_messages
    """

    def __init__(
        self,
        max_tokens: int = 8000,
        target_tokens: int = 6000,
        strategy: CompressionStrategy = CompressionStrategy.IMPORTANCE,
    ):
        """初始化压缩器。

        Args:
            max_tokens: 最大 token 数（触发压缩的阈值）
            target_tokens: 压缩后的目标 token 数
            strategy: 压缩策略
        """
        self.max_tokens = max_tokens
        self.target_tokens = target_tokens
        self.default_strategy = strategy

        # 重要性权重配置
        self.importance_weights = {
            "code_block": 10.0,  # 代码块
            "error_message": 8.0,  # 错误信息
            "decision": 7.0,  # 决策点
            "requirement": 6.0,  # 需求描述
            "architecture": 5.0,  # 架构设计
            "configuration": 4.0,  # 配置信息
            "normal": 1.0,  # 普通对话
        }

        # 压缩历史
        self.compression_history: list[CompressionResult] = []

        logger.info(
            f"ContextCompressor 初始化: max={max_tokens}, target={target_tokens}, strategy={strategy.value}"
        )

    def estimate_tokens(self, text: str) -> int:
        """估算文本的 token 数。

        简单估算：1 token ≈ 4 字符（英文）或 2 字符（中文）

        Args:
            text: 文本内容

        Returns:
            估算的 token 数
        """
        # 中文字符数
        chinese_chars = sum(1 for c in text if "一" <= c <= "鿿")
        # 其他字符
        other_chars = len(text) - chinese_chars

        # 估算：中文 2字符/token，其他 4字符/token
        return chinese_chars // 2 + other_chars // 4

    def calculate_importance(self, message: dict[str, Any]) -> MessageImportance:
        """计算消息重要性评分。

        Args:
            message: 消息字典 {role, content, metadata}

        Returns:
            重要性评分
        """
        content = message.get("content", "")
        role = message.get("role", "user")
        metadata = message.get("metadata", {})

        score = 0.0
        factors = {}

        # 1. 角色权重
        role_weight = {
            "system": 2.0,
            "assistant": 1.5,
            "user": 1.0,
        }
        role_score = role_weight.get(role, 1.0)
        score += role_score
        factors["role"] = role_score

        # 2. 内容类型权重
        content_score = self._calculate_content_score(content)
        score += content_score
        factors["content"] = content_score

        # 3. 元数据权重
        if metadata.get("is_error"):
            score += self.importance_weights["error_message"]
            factors["error"] = self.importance_weights["error_message"]

        if metadata.get("is_decision"):
            score += self.importance_weights["decision"]
            factors["decision"] = self.importance_weights["decision"]

        if metadata.get("is_code"):
            score += self.importance_weights["code_block"]
            factors["code"] = self.importance_weights["code_block"]

        # 4. 消息长度（过长的消息可能包含更多信息）
        length_bonus = min(len(content) / 1000, 2.0)  # 最多加 2 分
        score += length_bonus
        factors["length"] = length_bonus

        # 归一化到 0-10
        normalized_score = min(score, 10.0)

        message_id = metadata.get("id", hashlib.md5(content.encode()).hexdigest()[:8])

        return MessageImportance(
            message_id=message_id,
            score=normalized_score,
            factors=factors,
        )

    def _calculate_content_score(self, content: str) -> float:
        """根据内容类型计算分数。

        Args:
            content: 消息内容

        Returns:
            内容分数
        """
        score = 0.0
        content_lower = content.lower()

        # 检查是否包含代码块
        if "```" in content or "def " in content_lower or "class " in content_lower:
            score += self.importance_weights["code_block"]

        # 检查是否包含错误信息
        error_keywords = ["error", "exception", "traceback", "failed", "错误", "异常"]
        if any(kw in content_lower for kw in error_keywords):
            score += self.importance_weights["error_message"]

        # 检查是否包含决策关键词
        decision_keywords = ["决定", "选择", "方案", "plan", "decision", "选择"]
        if any(kw in content_lower for kw in decision_keywords):
            score += self.importance_weights["decision"]

        # 检查是否包含需求描述
        requirement_keywords = ["需要", "要求", "需求", "功能", "requirement"]
        if any(kw in content_lower for kw in requirement_keywords):
            score += self.importance_weights["requirement"]

        # 检查是否包含架构/设计相关内容
        architecture_keywords = ["架构", "设计", "结构", "模块", "architecture", "design"]
        if any(kw in content_lower for kw in architecture_keywords):
            score += self.importance_weights["architecture"]

        return score

    def compress(
        self,
        messages: list[dict[str, Any]],
        target_tokens: int | None = None,
        strategy: CompressionStrategy | None = None,
    ) -> CompressionResult:
        """压缩对话上下文。

        Args:
            messages: 消息列表
            target_tokens: 目标 token 数（默认使用初始化值）
            strategy: 压缩策略（默认使用初始化值）

        Returns:
            压缩结果
        """
        if not messages:
            return CompressionResult(
                original_count=0,
                compressed_count=0,
                compression_ratio=0.0,
                tokens_saved=0,
                strategy=strategy or self.default_strategy,
                compressed_messages=[],
            )

        target = target_tokens or self.target_tokens
        strat = strategy or self.default_strategy

        logger.info(
            f"开始压缩: {len(messages)} 条消息, 目标 {target} tokens, 策略 {strat.value}"
        )

        # 计算当前 token 数
        total_tokens = sum(self.estimate_tokens(msg.get("content", "")) for msg in messages)

        # 如果已经在目标范围内，无需压缩
        if total_tokens <= target:
            logger.info(f"无需压缩：当前 {total_tokens} tokens <= 目标 {target} tokens")
            return CompressionResult(
                original_count=len(messages),
                compressed_count=len(messages),
                compression_ratio=0.0,
                tokens_saved=0,
                strategy=strat,
                compressed_messages=messages,
                metadata={"reason": "no_compression_needed"},
            )

        # 根据策略压缩
        if strat == CompressionStrategy.SLIDING_WINDOW:
            compressed = self._compress_sliding_window(messages, target)
        elif strat == CompressionStrategy.SEMANTIC:
            compressed = self._compress_semantic(messages, target)
        elif strat == CompressionStrategy.IMPORTANCE:
            compressed = self._compress_importance(messages, target)
        else:
            raise ValueError(f"Unknown strategy: {strat}")

        # 计算压缩结果
        compressed_tokens = sum(self.estimate_tokens(msg.get("content", "")) for msg in compressed)
        compression_ratio = 1.0 - (compressed_tokens / total_tokens)

        result = CompressionResult(
            original_count=len(messages),
            compressed_count=len(compressed),
            compression_ratio=compression_ratio,
            tokens_saved=total_tokens - compressed_tokens,
            strategy=strat,
            compressed_messages=compressed,
            metadata={
                "original_tokens": total_tokens,
                "compressed_tokens": compressed_tokens,
                "target_tokens": target,
            },
        )

        # 记录压缩历史
        self.compression_history.append(result)

        logger.info(
            f"压缩完成: {len(messages)} → {len(compressed)} 条 "
            f"({compression_ratio:.1%} 压缩率, "
            f"{total_tokens} → {compressed_tokens} tokens)"
        )

        return result

    def _compress_sliding_window(
        self, messages: list[dict[str, Any]], target_tokens: int
    ) -> list[dict[str, Any]]:
        """滑动窗口压缩策略。

        保留最近的消息，直到达到目标 token 数。

        Args:
            messages: 消息列表
            target_tokens: 目标 token 数

        Returns:
            压缩后的消息列表
        """
        compressed = []
        current_tokens = 0

        # 从最新消息开始往前遍历
        for message in reversed(messages):
            msg_tokens = self.estimate_tokens(message.get("content", ""))

            if current_tokens + msg_tokens > target_tokens:
                # 如果加入这条消息会超限，检查是否可以部分保留
                if len(compressed) == 0:
                    # 如果压缩后列表为空，至少保留这条（截断）
                    truncated_content = message.get("content", "")[: msg_tokens * 4]
                    message = {**message, "content": truncated_content + "\n...[TRUNCATED]"}
                    compressed.append(message)
                break

            compressed.append(message)
            current_tokens += msg_tokens

        # 反转回原顺序
        return list(reversed(compressed))

    def _compress_semantic(
        self, messages: list[dict[str, Any]], target_tokens: int
    ) -> list[dict[str, Any]]:
        """语义压缩策略。

        合并语义相似的消息，减少重复内容。

        Args:
            messages: 消息列表
            target_tokens: 目标 token 数

        Returns:
            压缩后的消息列表
        """
        # 简化实现：基于滑动窗口 + 简单的重复检测
        compressed = []
        current_tokens = 0
        last_content_hash = None

        for message in reversed(messages):
            content = message.get("content", "")
            msg_tokens = self.estimate_tokens(content)

            # 计算内容哈希（用于检测重复）
            content_hash = hashlib.md5(content.encode()).hexdigest()[:8]

            # 跳过与上一条消息完全相同的内容
            if content_hash == last_content_hash:
                logger.debug(f"跳过重复消息: {content_hash}")
                continue

            if current_tokens + msg_tokens > target_tokens:
                if len(compressed) == 0:
                    # 至少保留一条（截断）
                    truncated = content[: msg_tokens * 4]
                    message = {**message, "content": truncated + "\n...[TRUNCATED]"}
                    compressed.append(message)
                break

            compressed.append(message)
            current_tokens += msg_tokens
            last_content_hash = content_hash

        return list(reversed(compressed))

    def _compress_importance(
        self, messages: list[dict[str, Any]], target_tokens: int
    ) -> list[dict[str, Any]]:
        """关键信息优先压缩策略。

        保留重要性评分高的消息，丢弃低重要性消息。

        Args:
            messages: 消息列表
            target_tokens: 目标 token 数

        Returns:
            压缩后的消息列表
        """
        # 计算每条消息的重要性
        scored_messages = []
        for i, msg in enumerate(messages):
            importance = self.calculate_importance(msg)
            scored_messages.append((importance.score, i, msg))

        # 按重要性降序排序
        scored_messages.sort(key=lambda x: x[0], reverse=True)

        # 贪心选择：优先保留高重要性的
        selected = []
        current_tokens = 0
        selected_indices = set()

        for score, original_index, message in scored_messages:
            msg_tokens = self.estimate_tokens(message.get("content", ""))

            if current_tokens + msg_tokens > target_tokens:
                # 如果已经满足了最低要求（保留最近的消息），停止
                if len(selected) >= len(messages) * 0.3:
                    break
                continue

            selected.append((original_index, message))
            selected_indices.add(original_index)
            current_tokens += msg_tokens

        # 按原始顺序排序
        selected.sort(key=lambda x: x[0])
        compressed = [msg for _, msg in selected]

        # 如果压缩后太短（丢失了太多最近的消息），补齐最近的
        if len(compressed) < len(messages) * 0.2:
            # 保留最后 20% 的消息
            keep_count = max(int(len(messages) * 0.2), 1)
            compressed = messages[-keep_count:]

        return compressed

    def should_compress(self, messages: list[dict[str, Any]]) -> bool:
        """检查是否需要压缩。

        Args:
            messages: 消息列表

        Returns:
            是否需要压缩
        """
        total_tokens = sum(self.estimate_tokens(msg.get("content", "")) for msg in messages)
        return total_tokens > self.max_tokens

    def get_compression_stats(self) -> dict[str, Any]:
        """获取压缩统计信息。

        Returns:
            统计信息
        """
        if not self.compression_history:
            return {
                "total_compressions": 0,
                "average_ratio": 0.0,
                "total_tokens_saved": 0,
            }

        total = len(self.compression_history)
        avg_ratio = sum(r.compression_ratio for r in self.compression_history) / total
        total_saved = sum(r.tokens_saved for r in self.compression_history)

        return {
            "total_compressions": total,
            "average_ratio": avg_ratio,
            "total_tokens_saved": total_saved,
            "strategy_distribution": {
                strat.value: sum(1 for r in self.compression_history if r.strategy == strat)
                for strat in CompressionStrategy
            },
        }

    def reset_history(self) -> None:
        """重置压缩历史。"""
        self.compression_history.clear()
        logger.info("压缩历史已重置")
