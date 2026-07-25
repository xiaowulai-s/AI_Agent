"""Linter 插件 - 示例插件。

提供自定义代码检查功能。
"""

from __future__ import annotations

import logging

from ias.plugin.plugin_manager import IASPlugin

logger = logging.getLogger(__name__)

# 插件信息
PLUGIN_INFO = {
    "name": "Linter 插件",
    "version": "1.0.0",
    "description": "提供自定义代码检查",
    "author": "IAS Team",
    "dependencies": [],
}


class LinterPlugin(IASPlugin):
    """Linter 插件。"""

    def on_load(self) -> None:
        """插件加载。"""
        logger.info("Linter 插件已加载")

    def get_tools(self) -> list:
        """获取插件工具。"""
        return []

    def lint_python(self, code: str) -> list[dict[str, str]]:
        """检查 Python 代码。

        Args:
            code: 代码内容

        Returns:
            问题列表
        """
        issues = []

        lines = code.split("\n")
        for i, line in enumerate(lines, 1):
            # 检查行长度
            if len(line) > 120:
                issues.append({
                    "line": i,
                    "type": "line-too-long",
                    "message": f"行过长 ({len(line)} 字符)",
                    "severity": "warning",
                })

            # 检查 TODO
            if "TODO" in line or "FIXME" in line:
                issues.append({
                    "line": i,
                    "type": "todo",
                    "message": "未处理的 TODO/FIXME",
                    "severity": "info",
                })

        return issues

    def lint_javascript(self, code: str) -> list[dict[str, str]]:
        """检查 JavaScript 代码。

        Args:
            code: 代码内容

        Returns:
            问题列表
        """
        issues = []

        lines = code.split("\n")
        for i, line in enumerate(lines, 1):
            # 检查 var 关键字（应该使用 let/const）
            if "var " in line and "//" not in line.split("var ")[0]:
                issues.append({
                    "line": i,
                    "type": "use-const-or-let",
                    "message": "使用 var 关键字（建议使用 let 或 const）",
                    "severity": "warning",
                })

        return issues
