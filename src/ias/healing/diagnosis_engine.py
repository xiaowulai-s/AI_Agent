"""诊断引擎 - 分析问题根因并生成修复建议。

核心能力：
1. 错误根因分析
2. 修复建议生成
3. 影响范围评估
4. 修复优先级排序
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from ias.healing.code_analyzer import CodeIssue

logger = logging.getLogger(__name__)


@dataclass
class Diagnosis:
    """诊断结果。"""

    issue: CodeIssue
    root_cause: str
    suggested_fix: str
    confidence: float  # 0.0 - 1.0
    affected_files: list[str] = field(default_factory=list)
    impact_assessment: str = "low"

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "issue": self.issue.to_dict(),
            "root_cause": self.root_cause,
            "suggested_fix": self.suggested_fix,
            "confidence": self.confidence,
            "affected_files": self.affected_files,
            "impact_assessment": self.impact_assessment,
        }


class DiagnosisEngine:
    """诊断引擎。

    分析代码问题的根因并生成修复建议。

    使用方式：
        engine = DiagnosisEngine()
        diagnosis = engine.diagnose(issue)
    """

    def __init__(self):
        """初始化诊断引擎。"""
        self.diagnosis_history: list[Diagnosis] = []
        self._load_diagnosis_rules()
        logger.info("DiagnosisEngine 初始化")

    def _load_diagnosis_rules(self) -> None:
        """加载诊断规则。"""
        self.rules = {
            "syntax_error": {
                "patterns": ["SyntaxError", "invalid syntax"],
                "root_causes": [
                    "缺少冒号",
                    "括号不匹配",
                    "缩进错误",
                ],
                "suggestions": [
                    "检查语法错误",
                    "查看错误行附近的代码",
                    "使用 Python 语法检查工具",
                ],
            },
            "import_error": {
                "patterns": ["ImportError", "ModuleNotFoundError"],
                "root_causes": [
                    "模块未安装",
                    "模块名拼写错误",
                    "PYTHONPATH 配置错误",
                ],
                "suggestions": [
                    "安装缺失的模块",
                    "检查模块名拼写",
                    "检查导入路径",
                ],
            },
            "name_error": {
                "patterns": ["NameError"],
                "root_causes": [
                    "变量未定义",
                    "拼写错误",
                    "作用域问题",
                ],
                "suggestions": [
                    "检查变量名拼写",
                    "确保变量在使用前定义",
                    "检查作用域",
                ],
            },
            "type_error": {
                "patterns": ["TypeError"],
                "root_causes": [
                    "类型不匹配",
                    "操作数类型错误",
                    "参数数量错误",
                ],
                "suggestions": [
                    "检查变量类型",
                    "使用类型转换",
                    "检查函数调用参数",
                ],
            },
            "attribute_error": {
                "patterns": ["AttributeError"],
                "root_causes": [
                    "对象没有该属性",
                    "拼写错误",
                    "对象类型错误",
                ],
                "suggestions": [
                    "检查对象类型",
                    "查看对象有哪些属性",
                    "检查属性名拼写",
                ],
            },
            "performance": {
                "patterns": ["性能", "慢", "timeout"],
                "root_causes": [
                    "算法复杂度高",
                    "数据库查询未优化",
                    "循环过多",
                ],
                "suggestions": [
                    "优化算法",
                    "添加索引",
                    "减少循环嵌套",
                ],
            },
            "security": {
                "patterns": ["password", "api_key", "secret", "token"],
                "root_causes": [
                    "硬编码敏感信息",
                    "未加密存储",
                    "日志泄露",
                ],
                "suggestions": [
                    "使用环境变量",
                    "加密存储",
                    "从日志中移除敏感信息",
                ],
            },
        }

    def diagnose(self, issue: CodeIssue) -> Diagnosis:
        """诊断问题。

        Args:
            issue: 代码问题

        Returns:
            诊断结果
        """
        logger.info(f"诊断问题: {issue.issue_type} - {issue.message}")

        # 根据问题类型和严重程度诊断
        if issue.issue_type == "error":
            root_cause, fix, confidence = self._diagnose_error(issue)
        elif issue.issue_type == "security":
            root_cause, fix, confidence = self._diagnose_security(issue)
        elif issue.issue_type == "performance":
            root_cause, fix, confidence = self._diagnose_performance(issue)
        elif issue.issue_type == "style":
            root_cause, fix, confidence = self._diagnose_style(issue)
        else:
            root_cause = "未知原因"
            fix = issue.suggestion or "检查代码"
            confidence = 0.5

        diagnosis = Diagnosis(
            issue=issue,
            root_cause=root_cause,
            suggested_fix=fix,
            confidence=confidence,
            affected_files=[issue.location],
            impact_assessment=self._assess_impact(issue),
        )

        self.diagnosis_history.append(diagnosis)
        logger.info(f"诊断完成: {root_cause} (置信度: {confidence:.2f})")

        return diagnosis

    def _diagnose_error(self, issue: CodeIssue) -> tuple[str, str, float]:
        """诊断错误问题。

        Args:
            issue: 代码问题

        Returns:
            (根因, 修复建议, 置信度)
        """
        message = issue.message.lower()

        if "syntax" in message:
            return (
                "Python 语法错误",
                "检查并修复语法错误，参考 Python 文档",
                0.8,
            )

        elif "import" in message or "module" in message:
            return (
                "模块导入失败",
                "安装缺失的模块或修复导入路径",
                0.9,
            )

        elif "name" in message:
            return (
                "变量未定义",
                "检查变量名拼写，确保在使用前定义",
                0.85,
            )

        elif "type" in message:
            return (
                "类型不匹配",
                "检查变量类型，必要时进行类型转换",
                0.8,
            )

        elif "attribute" in message:
            return (
                "对象属性访问错误",
                "检查对象类型和属性名",
                0.75,
            )

        else:
            return (
                "未知错误",
                "查看详细错误信息并检查代码",
                0.5,
            )

    def _diagnose_security(self, issue: CodeIssue) -> tuple[str, str, float]:
        """诊断安全问题。

        Args:
            issue: 代码问题

        Returns:
            (根因, 修复建议, 置信度)
        """
        return (
            "硬编码敏感信息",
            "将敏感信息移到环境变量或配置文件中",
            0.95,
        )

    def _diagnose_performance(self, issue: CodeIssue) -> tuple[str, str, float]:
        """诊断性能问题。

        Args:
            issue: 代码问题

        Returns:
            (根因, 修复建议, 置信度)
        """
        return (
            "代码性能不佳",
            "优化算法或数据结构，减少不必要的计算",
            0.7,
        )

    def _diagnose_style(self, issue: CodeIssue) -> tuple[str, str, float]:
        """诊断风格问题。

        Args:
            issue: 代码问题

        Returns:
            (根因, 修复建议, 置信度)
        """
        return (
            "代码风格不符合规范",
            issue.suggestion or "遵循项目代码规范",
            0.9,
        )

    def _assess_impact(self, issue: CodeIssue) -> str:
        """评估影响范围。

        Args:
            issue: 代码问题

        Returns:
            影响等级
        """
        if issue.severity == "critical":
            return "high"
        elif issue.severity == "high":
            return "medium"
        else:
            return "low"

    def get_diagnosis_stats(self) -> dict[str, Any]:
        """获取诊断统计。

        Returns:
            统计信息
        """
        if not self.diagnosis_history:
            return {"total_diagnoses": 0}

        total = len(self.diagnosis_history)
        avg_confidence = sum(d.confidence for d in self.diagnosis_history) / total

        return {
            "total_diagnoses": total,
            "average_confidence": avg_confidence,
        }
