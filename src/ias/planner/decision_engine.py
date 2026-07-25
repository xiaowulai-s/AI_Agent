"""决策引擎 - 分析执行结果，做出智能决策。

核心能力：
1. 分析执行结果
2. 识别问题
3. 做出决策（继续/回滚/调整）
4. 基于历史经验优化
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class DecisionType(Enum):
    """决策类型。"""

    CONTINUE = "continue"  # 继续执行
    RETRY = "retry"  # 重试
    ROLLBACK = "rollback"  # 回滚
    ADJUST = "adjust"  # 调整策略
    ABORT = "abort"  # 终止


@dataclass
class Decision:
    """决策结果。"""

    decision_type: DecisionType
    reason: str
    confidence: float  # 0.0 - 1.0
    suggested_action: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "decision_type": self.decision_type.value,
            "reason": self.reason,
            "confidence": self.confidence,
            "suggested_action": self.suggested_action,
            "metadata": self.metadata,
        }


class DecisionEngine:
    """决策引擎。

    分析执行结果并做出智能决策。

    使用方式：
        engine = DecisionEngine()
        decision = engine.make_decision(execution_result)
    """

    def __init__(self, use_llm: bool = True):
        """初始化决策引擎。

        Args:
            use_llm: 是否使用 LLM 辅助决策
        """
        self.use_llm = use_llm
        self.decision_history: list[Decision] = []
        logger.info(f"DecisionEngine 初始化 (use_llm={use_llm})")

    def make_decision(self, execution_result: dict[str, Any]) -> Decision:
        """做出决策。

        Args:
            execution_result: 执行结果

        Returns:
            决策
        """
        success = execution_result.get("success", False)
        error = execution_result.get("error")
        step_type = execution_result.get("step_type", "unknown")

        logger.info(f"分析执行结果: success={success}, type={step_type}")

        # 1. 成功的情况
        if success:
            return Decision(
                decision_type=DecisionType.CONTINUE,
                reason="执行成功",
                confidence=1.0,
                suggested_action="继续下一步",
            )

        # 2. 失败的情况
        if not error:
            # 未知错误
            return Decision(
                decision_type=DecisionType.RETRY,
                reason="执行失败但无错误信息",
                confidence=0.5,
                suggested_action="重试一次",
            )

        # 3. 根据错误类型判断
        error_type = self._classify_error(error)

        if error_type == "syntax_error":
            # 语法错误，应该回滚
            return Decision(
                decision_type=DecisionType.ROLLBACK,
                reason=f"语法错误: {error}",
                confidence=0.8,
                suggested_action="回滚并重新生成",
                metadata={"error_type": "syntax"},
            )

        elif error_type == "import_error":
            # 导入错误，可能是依赖问题
            return Decision(
                decision_type=DecisionType.ADJUST,
                reason=f"导入错误: {error}",
                confidence=0.7,
                suggested_action="检查依赖并重新生成",
                metadata={"error_type": "import"},
            )

        elif error_type == "test_failure":
            # 测试失败，尝试修复
            return Decision(
                decision_type=DecisionType.ADJUST,
                reason=f"测试失败: {error}",
                confidence=0.6,
                suggested_action="分析失败原因并修复",
                metadata={"error_type": "test"},
            )

        elif error_type == "timeout":
            # 超时，重试
            return Decision(
                decision_type=DecisionType.RETRY,
                reason=f"执行超时: {error}",
                confidence=0.7,
                suggested_action="重试（可能增加超时时间）",
                metadata={"error_type": "timeout"},
            )

        else:
            # 未知错误，默认重试
            return Decision(
                decision_type=DecisionType.RETRY,
                reason=f"未知错误: {error}",
                confidence=0.5,
                suggested_action="重试一次，如果仍然失败则人工介入",
            )

    def _classify_error(self, error: str) -> str:
        """分类错误类型。

        Args:
            error: 错误信息

        Returns:
            错误类型
        """
        error_lower = error.lower()

        if "syntaxerror" in error_lower or "invalid syntax" in error_lower:
            return "syntax_error"
        elif "importerror" in error_lower or "modulenotfounderror" in error_lower:
            return "import_error"
        elif "test" in error_lower and ("fail" in error_lower or "error" in error_lower):
            return "test_failure"
        elif "timeout" in error_lower or "timed out" in error_lower:
            return "timeout"
        else:
            return "unknown"

    def record_decision(self, decision: Decision) -> None:
        """记录决策历史。

        Args:
            decision: 决策结果
        """
        self.decision_history.append(decision)
        logger.info(f"记录决策: {decision.decision_type.value} (置信度: {decision.confidence})")

    def get_decision_stats(self) -> dict[str, Any]:
        """获取决策统计。

        Returns:
            统计信息
        """
        if not self.decision_history:
            return {"total_decisions": 0}

        total = len(self.decision_history)
        by_type = {}
        for d in self.decision_history:
            t = d.decision_type.value
            by_type[t] = by_type.get(t, 0) + 1

        avg_confidence = sum(d.confidence for d in self.decision_history) / total

        return {
            "total_decisions": total,
            "by_type": by_type,
            "average_confidence": avg_confidence,
        }
