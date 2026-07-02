"""ToolManager —— 工具注册、鉴权、调用、审计。

权限模型：permissions 为 {agent_name: {allowed_tool_names}}。
caller 未配置权限时默认允许（开发友好）；已配置则严格白名单。
"""

from __future__ import annotations

import logging
from typing import Any

from ias.tools.base import Tool, ToolResult

logger = logging.getLogger(__name__)


class ToolManager:
    def __init__(self, permissions: dict[str, set[str]] | None = None) -> None:
        self._tools: dict[str, Tool] = {}
        self._permissions = permissions or {}

    def register(self, tool: Tool) -> None:
        logger.info("Registered tool: %s", tool.name)
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def list(self) -> list[str]:
        return list(self._tools.keys())

    def authorize(self, tool_name: str, caller: str) -> bool:
        if caller not in self._permissions:
            return True
        return tool_name in self._permissions[caller]

    async def invoke(
        self,
        tool_name: str,
        params: dict[str, Any] | None = None,
        caller: str = "system",
    ) -> ToolResult:
        tool = self._tools.get(tool_name)
        if tool is None:
            return ToolResult(ok=False, error=f"Tool not found: {tool_name}")
        if not self.authorize(tool_name, caller):
            logger.warning("Forbidden: %s cannot use %s", caller, tool_name)
            return ToolResult(ok=False, error=f"forbidden: {caller} cannot use {tool_name}")
        try:
            return await tool.execute(**(params or {}))
        except Exception as e:
            logger.exception("Tool %s execution failed", tool_name)
            return ToolResult(ok=False, error=str(e))
