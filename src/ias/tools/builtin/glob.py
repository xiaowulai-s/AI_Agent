"""GlobTool —— 文件模式匹配（Claude Code 风格）。

核心能力：
1. 文件路径模式匹配（支持 ** 递归）
2. 文件类型过滤
3. 返回匹配的文件列表
4. 支持排除模式
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from ias.tools.base import Tool, ToolResult
from ias.tools.schema import object_schema, string_schema

logger = logging.getLogger(__name__)


class GlobTool(Tool):
    """文件模式匹配。

    使用方式:
    - 查找所有 Python 文件: pattern="**/*.py"
    - 查找配置文件: pattern="**/*.yaml"
    - 查找特定目录: pattern="src/**/*.py"
    - 排除测试文件: pattern="**/*.py", exclude="**/test_*.py"
    """

    name = "glob"
    description = "文件路径模式匹配（支持 ** 递归和排除模式）"
    parameters = object_schema(
        properties={
            "pattern": string_schema("文件匹配模式（支持 ** 递归，如 **/*.py）"),
            "path": string_schema("搜索路径（默认当前目录）"),
            "exclude": string_schema("排除模式（逗号分隔，如 **/test_*.py）"),
        },
        required=["pattern"],
    )

    def __init__(self, workspace_root: str | Path):
        super().__init__()
        self._root = Path(workspace_root).resolve()
        self._root.mkdir(parents=True, exist_ok=True)

    def _resolve_safe(self, rel_path: str) -> Path | None:
        """将相对路径解析到 workspace 根下，越界返回 None。"""
        target = (self._root / rel_path).resolve()
        try:
            target.relative_to(self._root)
        except ValueError:
            return None
        return target

    def _should_exclude(self, filepath: Path, exclude_pattern: str) -> bool:
        """检查文件是否应该被排除。"""
        if not exclude_pattern:
            return False

        exclude_patterns = [p.strip() for p in exclude_pattern.split(",")]

        # 使用 Path.match() 进行匹配
        for pattern in exclude_patterns:
            if filepath.match(pattern):
                return True
            # 检查相对路径匹配
            try:
                rel_path = filepath.relative_to(self._root)
                if rel_path.match(pattern):
                    return True
            except ValueError:
                pass

        return False

    async def execute(self, **params: Any) -> ToolResult:
        """执行文件匹配。

        Args:
            pattern: 文件匹配模式
            path: 搜索路径
            exclude: 排除模式

        Returns:
            ToolResult(ok=True, data={files, count})
        """
        pattern = params.get("pattern", "")
        search_path = params.get("path", ".")
        exclude_pattern = params.get("exclude", "")

        if not pattern:
            return ToolResult(ok=False, error="pattern is required")

        # 路径安全检查
        safe_path = self._resolve_safe(search_path)
        if safe_path is None:
            return ToolResult(ok=False, error="path escapes workspace")

        if not safe_path.exists():
            return ToolResult(ok=False, error=f"path not found: {search_path}")

        try:
            matches = []

            if safe_path.is_file():
                # 单个文件
                if not self._should_exclude(safe_path, exclude_pattern):
                    matches.append(str(safe_path.relative_to(self._root)))
            else:
                # 递归搜索目录
                for filepath in safe_path.rglob("*"):
                    if not filepath.is_file():
                        continue

                    # 检查是否匹配主模式
                    rel_path = filepath.relative_to(self._root)

                    # 使用 rglob 风格匹配
                    # 将 **/*.py 转换为 ** 和 *.py
                    if "**" in pattern:
                        # 递归匹配
                        parts = pattern.split("**")
                        if len(parts) == 2:
                            prefix, suffix = parts
                            # 检查路径是否匹配
                            try:
                                # 尝试相对路径匹配
                                if rel_path.match(pattern.lstrip("./")):
                                    if not self._should_exclude(filepath, exclude_pattern):
                                        matches.append(str(rel_path))
                            except Exception:
                                pass
                    else:
                        # 简单匹配
                        try:
                            if rel_path.match(pattern.lstrip("./")):
                                if not self._should_exclude(filepath, exclude_pattern):
                                    matches.append(str(rel_path))
                        except Exception:
                            pass

            # 排序（按路径）
            matches.sort()

            logger.info(
                "Glob search completed: pattern=%s, matches=%d",
                pattern, len(matches)
            )

            return ToolResult(
                ok=True,
                data={
                    "files": matches,
                    "count": len(matches),
                    "pattern": pattern,
                }
            )

        except Exception as e:
            logger.exception("Glob search failed")
            return ToolResult(ok=False, error=str(e))
