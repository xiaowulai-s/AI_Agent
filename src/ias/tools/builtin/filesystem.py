"""FilesystemTool —— 工作区安全文件读写工具。

所有路径相对于 workspace 根目录，禁止越界访问外部文件。
Agent 生成项目产物时通过此工具落盘，便于审计与权限管控。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ias.tools.base import Tool, ToolResult
from ias.tools.schema import object_schema, string_schema


class FilesystemTool(Tool):
    name = "filesystem"
    description = "在工作区内读写文件、创建目录、检查文件是否存在"
    parameters = object_schema(
        properties={
            "action": string_schema(
                "操作类型", enum=["read", "write", "list", "mkdir", "exists"]
            ),
            "path": string_schema("相对 workspace 的路径"),
            "content": string_schema("write 操作时写入的文本内容"),
        },
        required=["action", "path"],
    )

    def __init__(self, root: str | Path) -> None:
        self._root = Path(root).resolve()
        self._root.mkdir(parents=True, exist_ok=True)

    def _resolve_safe(self, rel_path: str) -> Path | None:
        """将相对路径解析到 workspace 根下，越界返回 None。"""
        target = (self._root / rel_path).resolve()
        try:
            target.relative_to(self._root)
        except ValueError:
            return None
        return target

    async def execute(self, **params: Any) -> ToolResult:
        action = params.get("action", "")
        rel_path = params.get("path", "")
        safe = self._resolve_safe(rel_path)
        if safe is None:
            return ToolResult(ok=False, error="path escapes workspace")

        if action == "read":
            if not safe.exists():
                return ToolResult(ok=False, error=f"not found: {rel_path}")
            return ToolResult(ok=True, data=safe.read_text(encoding="utf-8"))

        if action == "write":
            content = params.get("content")
            if content is None:
                return ToolResult(ok=False, error="write requires 'content'")
            safe.parent.mkdir(parents=True, exist_ok=True)
            safe.write_text(content, encoding="utf-8")
            return ToolResult(ok=True, data=str(safe.relative_to(self._root)))

        if action == "list":
            if not safe.exists():
                return ToolResult(ok=False, error=f"not found: {rel_path}")
            entries = [p.name for p in safe.iterdir()]
            return ToolResult(ok=True, data=entries)

        if action == "mkdir":
            safe.mkdir(parents=True, exist_ok=True)
            return ToolResult(ok=True, data=str(safe.relative_to(self._root)))

        if action == "exists":
            return ToolResult(ok=True, data=safe.exists())

        return ToolResult(ok=False, error=f"unknown action: {action}")
