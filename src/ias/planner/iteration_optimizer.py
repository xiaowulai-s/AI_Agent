"""迭代优化器 - 自动检测质量问题并生成改进建议。

核心能力：
1. 自动检测质量问题
2. 生成改进建议
3. 执行优化操作
4. 验证优化效果
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class QualityIssue:
    """质量问题。"""

    issue_type: str  # "performance", "maintainability", "security", "style"
    severity: str  # "critical", "high", "medium", "low"
    location: str  # 文件路径或代码位置
    description: str
    suggestion: str = ""

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "issue_type": self.issue_type,
            "severity": self.severity,
            "location": self.location,
            "description": self.description,
            "suggestion": self.suggestion,
        }


@dataclass
class OptimizationResult:
    """优化结果。"""

    issue: QualityIssue
    success: bool
    changes_made: list[str] = field(default_factory=list)
    error: str = ""

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "issue": self.issue.to_dict(),
            "success": self.success,
            "changes_made": self.changes_made,
            "error": self.error,
        }


class IterationOptimizer:
    """迭代优化器。

    检测代码质量问题并自动优化。

    使用方式：
        optimizer = IterationOptimizer()
        issues = optimizer.detect_issues(code)
        results = optimizer.optimize(issues)
    """

    def __init__(self):
        """初始化优化器。"""
        self.optimization_history: list[OptimizationResult] = []
        logger.info("IterationOptimizer 初始化")

    def detect_issues(self, code: str, file_path: str = "unknown") -> list[QualityIssue]:
        """检测代码质量问题。

        Args:
            code: 代码内容
            file_path: 文件路径

        Returns:
            质量问题列表
        """
        issues = []

        # 1. 检查性能问题
        issues.extend(self._check_performance(code, file_path))

        # 2. 检查可维护性问题
        issues.extend(self._check_maintainability(code, file_path))

        # 3. 检查安全问题
        issues.extend(self._check_security(code, file_path))

        # 4. 检查代码风格
        issues.extend(self._check_style(code, file_path))

        logger.info(f"检测到 {len(issues)} 个质量问题")
        return issues

    def _check_performance(self, code: str, file_path: str) -> list[QualityIssue]:
        """检查性能问题。

        Args:
            code: 代码内容
            file_path: 文件路径

        Returns:
            问题列表
        """
        issues = []

        # 检查循环中的重复计算
        if "for " in code and "range(len(" in code:
            issues.append(QualityIssue(
                issue_type="performance",
                severity="medium",
                location=file_path,
                description="在循环中重复调用 len()",
                suggestion="将 len() 移到循环外",
            ))

        # 检查字符串拼接
        if code.count("+") > 10 and "join(" not in code:
            issues.append(QualityIssue(
                issue_type="performance",
                severity="low",
                location=file_path,
                description="大量字符串拼接",
                suggestion="使用 str.join() 或 f-string",
            ))

        return issues

    def _check_maintainability(self, code: str, file_path: str) -> list[QualityIssue]:
        """检查可维护性问题。

        Args:
            code: 代码内容
            file_path: 文件路径

        Returns:
            问题列表
        """
        issues = []

        # 检查函数长度
        lines = code.split("\n")
        in_function = False
        function_start = 0
        function_name = ""

        for i, line in enumerate(lines):
            if line.startswith("def "):
                if in_function and (i - function_start) > 50:
                    issues.append(QualityIssue(
                        issue_type="maintainability",
                        severity="medium",
                        location=f"{file_path}:{function_start}",
                        description=f"函数 {function_name} 过长（{i - function_start} 行）",
                        suggestion="拆分为更小的函数",
                    ))
                in_function = True
                function_start = i
                function_name = line.split("(")[0].replace("def ", "")

        return issues

    def _check_security(self, code: str, file_path: str) -> list[QualityIssue]:
        """检查安全问题。

        Args:
            code: 代码内容
            file_path: 文件路径

        Returns:
            问题列表
        """
        issues = []

        # 检查硬编码密钥
        dangerous_patterns = [
            ("password", "硬编码密码"),
            ("api_key", "硬编码 API Key"),
            ("secret", "硬编码密钥"),
        ]

        for pattern, desc in dangerous_patterns:
            if pattern in code.lower() and ("=" in code or ":" in code):
                # 排除注释和示例
                lines = code.split("\n")
                for i, line in enumerate(lines, 1):
                    if pattern in line.lower() and not line.strip().startswith("#"):
                        issues.append(QualityIssue(
                            issue_type="security",
                            severity="critical",
                            location=f"{file_path}:{i}",
                            description=desc,
                            suggestion="使用环境变量或配置文件",
                        ))

        return issues

    def _check_style(self, code: str, file_path: str) -> list[QualityIssue]:
        """检查代码风格。

        Args:
            code: 代码内容
            file_path: 文件路径

        Returns:
            问题列表
        """
        issues = []

        # 检查行长度
        lines = code.split("\n")
        for i, line in enumerate(lines, 1):
            if len(line) > 120:
                issues.append(QualityIssue(
                    issue_type="style",
                    severity="low",
                    location=f"{file_path}:{i}",
                    description=f"行过长（{len(line)}字符）",
                    suggestion="拆分到多行",
                ))

        # 检查 TODO 注释
        for i, line in enumerate(lines, 1):
            if "TODO" in line or "FIXME" in line:
                issues.append(QualityIssue(
                    issue_type="style",
                    severity="low",
                    location=f"{file_path}:{i}",
                    description="未处理的 TODO/FIXME",
                    suggestion="完成或创建 Issue",
                ))

        return issues

    def generate_suggestion(self, issue: QualityIssue) -> str:
        """生成改进建议。

        Args:
            issue: 质量问题

        Returns:
            改进建议
        """
        if issue.suggestion:
            return issue.suggestion

        suggestions = {
            "performance": "考虑优化算法或数据结构",
            "maintainability": "考虑重构以提高可读性",
            "security": "立即修复安全问题",
            "style": "遵循代码规范",
        }

        return suggestions.get(issue.issue_type, "检查并修复此问题")

    def optimize(self, issues: list[QualityIssue]) -> list[OptimizationResult]:
        """优化代码质量问题。

        Args:
            issues: 质量问题列表

        Returns:
            优化结果列表
        """
        results = []

        for issue in issues:
            logger.info(f"优化问题: {issue.issue_type} - {issue.description}")

            # 这里可以实现具体的优化逻辑
            # 目前仅记录问题
            result = OptimizationResult(
                issue=issue,
                success=False,  # 手动优化
                changes_made=[],
                suggestion=self.generate_suggestion(issue),
            )
            results.append(result)
            self.optimization_history.append(result)

        logger.info(f"优化完成: {len(results)} 个问题待处理")
        return results

    def get_optimization_stats(self) -> dict[str, Any]:
        """获取优化统计。

        Returns:
            统计信息
        """
        if not self.optimization_history:
            return {"total_issues": 0}

        total = len(self.optimization_history)
        by_type = {}
        by_severity = {}

        for r in self.optimization_history:
            t = r.issue.issue_type
            s = r.issue.severity
            by_type[t] = by_type.get(t, 0) + 1
            by_severity[s] = by_severity.get(s, 0) + 1

        success_count = sum(1 for r in self.optimization_history if r.success)

        return {
            "total_issues": total,
            "by_type": by_type,
            "by_severity": by_severity,
            "success_rate": success_count / total if total > 0 else 0,
        }
