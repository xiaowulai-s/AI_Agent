"""代码格式化插件 - 示例插件。

提供代码格式化功能。
"""

from __future__ import annotations

import logging

from ias.plugin.plugin_manager import IASPlugin

logger = logging.getLogger(__name__)

# 插件信息
PLUGIN_INFO = {
    "name": "代码格式化插件",
    "version": "1.0.0",
    "description": "提供代码格式化工具",
    "author": "IAS Team",
    "dependencies": ["black>=24.0"],
}


class CodeFormatterPlugin(IASPlugin):
    """代码格式化插件。"""

    def on_load(self) -> None:
        """插件加载。"""
        logger.info("代码格式化插件已加载")

    def get_tools(self) -> list:
        """获取插件工具。"""
        return []

    def format_code(self, code: str, language: str = "python") -> str:
        """格式化代码。

        Args:
            code: 代码内容
            language: 编程语言

        Returns:
            格式化后的代码
        """
        if language == "python":
            try:
                import black

                mode = black.Mode(line_length=100)
                return black.format_str(code, mode=mode)
            except ImportError:
                logger.warning("black 未安装，返回原始代码")
                return code
        else:
            logger.warning(f"不支持的语言: {language}")
            return code
