"""Tool 抽象基类与 ToolResult。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolResult:
    ok: bool
    data: Any = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class Tool(ABC):
    name: str = ""
    permissions: set[str] = set()
    description: str = ""
    parameters: dict[str, Any] = {}

    @abstractmethod
    async def execute(self, **params: Any) -> ToolResult:
        """执行工具。参数由调用方按 parameters schema 传入。"""
