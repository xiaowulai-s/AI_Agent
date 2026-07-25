"""代码分析器 - 静态代码分析和错误检测。

核心能力：
1. 静态代码分析
2. 错误检测
3. 性能问题识别
4. 代码异味检测
"""

from __future__ import annotations

import ast
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class CodeIssue:
    """代码问题。"""

    issue_type: str  # "error", "warning", "style", "performance", "security"
    severity: str  # "critical", "high", "medium", "low"
    location: str  # 文件路径:行号
    line_number: int
    column: int
    message: str
    code_snippet: str = ""
    suggestion: str = ""

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "issue_type": self.issue_type,
            "severity": self.severity,
            "location": self.location,
            "line_number": self.line_number,
            "column": self.column,
            "message": self.message,
            "code_snippet": self.code_snippet,
            "suggestion": self.suggestion,
        }


class CodeAnalyzer:
    """代码分析器。

    静态分析代码，检测潜在问题。

    使用方式：
        analyzer = CodeAnalyzer()
        issues = analyzer.analyze_file("main.py")
    """

    def __init__(self):
        """初始化分析器。"""
        self.rules: list[dict[str, Any]] = []
        self._load_default_rules()
        logger.info("CodeAnalyzer 初始化")

    def _load_default_rules(self) -> None:
        """加载默认规则。"""
        self.rules = [
            {
                "id": "no_print_statements",
                "name": "避免使用 print",
                "type": "style",
                "severity": "low",
                "description": "使用 logging 替代 print",
            },
            {
                "id": "no_bare_except",
                "name": "避免裸 except",
                "type": "error",
                "severity": "high",
                "description": "使用具体的异常类型",
            },
            {
                "id": "no_mutable_default",
                "name": "避免可变默认参数",
                "type": "error",
                "severity": "high",
                "description": "使用 None 作为默认值",
            },
            {
                "id": "check_type_annotations",
                "name": "检查类型注解",
                "type": "style",
                "severity": "low",
                "description": "函数应有类型注解",
            },
        ]

    def analyze_file(self, file_path: str | Path) -> list[CodeIssue]:
        """分析单个文件。

        Args:
            file_path: 文件路径

        Returns:
            问题列表
        """
        file_path = Path(file_path)

        if not file_path.exists():
            logger.error(f"文件不存在: {file_path}")
            return []

        try:
            code = file_path.read_text(encoding="utf-8")
            return self.analyze_code(code, str(file_path))
        except Exception as e:
            logger.error(f"分析文件失败 {file_path}: {e}")
            return []

    def analyze_code(self, code: str, file_path: str = "unknown") -> list[CodeIssue]:
        """分析代码字符串。

        Args:
            code: 代码内容
            file_path: 文件路径（用于报告）

        Returns:
            问题列表
        """
        issues = []

        # 1. AST 分析
        issues.extend(self._analyze_ast(code, file_path))

        # 2. 文本分析（简单规则）
        issues.extend(self._analyze_text(code, file_path))

        logger.info(f"分析完成: {file_path}, 发现 {len(issues)} 个问题")
        return issues

    def _analyze_ast(self, code: str, file_path: str) -> list[CodeIssue]:
        """使用 AST 分析代码。

        Args:
            code: 代码内容
            file_path: 文件路径

        Returns:
            问题列表
        """
        issues = []

        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            # 语法错误
            issues.append(CodeIssue(
                issue_type="error",
                severity="critical",
                location=f"{file_path}:{e.lineno}",
                line_number=e.lineno,
                column=e.offset or 0,
                message=f"语法错误: {e.msg}",
                code_snippet=e.text or "",
                suggestion="修复语法错误",
            ))
            return issues

        # 遍历 AST 节点
        for node in ast.walk(tree):
            # 检查裸 except
            if isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    line = node.lineno if hasattr(node, 'lineno') else 0
                    issues.append(CodeIssue(
                        issue_type="error",
                        severity="high",
                        location=f"{file_path}:{line}",
                        line_number=line,
                        column=0,
                        message="使用裸 except 捕获所有异常",
                        suggestion="指定具体的异常类型",
                    ))

            # 检查可变默认参数
            if isinstance(node, ast.FunctionDef):
                for default in node.args.defaults:
                    if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                        line = node.lineno if hasattr(node, 'lineno') else 0
                        issues.append(CodeIssue(
                            issue_type="error",
                            severity="high",
                            location=f"{file_path}:{line}",
                            line_number=line,
                            column=0,
                            message="使用可变对象作为默认参数",
                            suggestion="使用 None 作为默认值，然后在函数内初始化",
                        ))

        return issues

    def _analyze_text(self, code: str, file_path: str) -> list[CodeIssue]:
        """文本分析（简单规则）。

        Args:
            code: 代码内容
            file_path: 文件路径

        Returns:
            问题列表
        """
        issues = []
        lines = code.split("\n")

        for i, line in enumerate(lines, 1):
            # 检查 print 语句
            if line.strip().startswith("print(") and not line.strip().startswith("#"):
                issues.append(CodeIssue(
                    issue_type="style",
                    severity="low",
                    location=f"{file_path}:{i}",
                    line_number=i,
                    column=0,
                    message="使用 print 语句",
                    code_snippet=line.strip(),
                    suggestion="使用 logging 模块",
                ))

            # 检查行长度
            if len(line) > 120:
                issues.append(CodeIssue(
                    issue_type="style",
                    severity="low",
                    location=f"{file_path}:{i}",
                    line_number=i,
                    column=120,
                    message=f"行过长（{len(line)} 字符）",
                    code_snippet=line[:80] + "..." if len(line) > 80 else line,
                    suggestion="拆分到多行",
                ))

            # 检查 TODO
            if "TODO" in line or "FIXME" in line:
                issues.append(CodeIssue(
                    issue_type="style",
                    severity="low",
                    location=f"{file_path}:{i}",
                    line_number=i,
                    column=0,
                    message="未处理的 TODO/FIXME",
                    code_snippet=line.strip(),
                    suggestion="完成或创建 Issue",
                ))

        return issues

    def get_summary(self, issues: list[CodeIssue]) -> dict[str, Any]:
        """获取分析摘要。

        Args:
            issues: 问题列表

        Returns:
            摘要信息
        """
        by_type = {}
        by_severity = {}

        for issue in issues:
            t = issue.issue_type
            s = issue.severity
            by_type[t] = by_type.get(t, 0) + 1
            by_severity[s] = by_severity.get(s, 0) + 1

        return {
            "total_issues": len(issues),
            "by_type": by_type,
            "by_severity": by_severity,
        }
