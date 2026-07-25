"""GrepTool —— 在文件中搜索文本（Claude Code 风格）。

核心能力：
1. 正则表达式搜索
2. 文件 Glob 匹配（如 *.py）
3. 多种输出模式（content/files/count）
4. 上下文行显示
"""

from __future__ import annotations

import fnmatch
import logging
import re
from pathlib import Path
from typing import Any

from ias.tools.base import Tool, ToolResult
from ias.tools.schema import object_schema, string_schema

logger = logging.getLogger(__name__)


class GrepTool(Tool):
    """在文件中搜索正则表达式。

    使用方式:
    - 搜索所有 Python 文件中的 "def " 函数定义
    - 搜索包含 "TODO" 的所有文件
    - 统计某个模式的出现次数
    """

    name = "grep"
    description = "在文件中搜索正则表达式，支持文件匹配和上下文显示"
    parameters = object_schema(
        properties={
            "pattern": string_schema("正则表达式模式"),
            "path": string_schema("搜索路径（默认当前目录）"),
            "glob": string_schema("文件匹配模式（如 *.py、*.json，默认搜索所有文件）"),
            "output_mode": string_schema(
                "输出模式",
                enum=["content", "files", "count"]
            ),
            "context_lines": string_schema(
                "显示上下文行数（默认 2）",
                enum=["0", "1", "2", "3", "5"]
            ),
            "case_sensitive": string_schema(
                "是否区分大小写（默认 true）",
                enum=["true", "false"]
            ),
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

    def _should_search_file(self, filepath: Path, pattern: str) -> bool:
        """检查文件是否应该被搜索（基于 glob 模式）。"""
        if not pattern:
            return True

        # 支持多个 glob 模式（逗号分隔）
        patterns = [p.strip() for p in pattern.split(",")]
        for glob_pattern in patterns:
            if fnmatch.fnmatch(filepath.name, glob_pattern):
                return True
        return False

    async def execute(self, **params: Any) -> ToolResult:
        """执行搜索。

        Args:
            pattern: 正则表达式
            path: 搜索路径
            glob: 文件匹配模式
            output_mode: 输出模式（content/files/count）
            context_lines: 上下文行数
            case_sensitive: 是否区分大小写

        Returns:
            ToolResult(ok=True, data=matches)
        """
        pattern = params.get("pattern", "")
        search_path = params.get("path", ".")
        glob_pattern = params.get("glob", "")
        output_mode = params.get("output_mode", "content")
        context_lines = int(params.get("context_lines", "2"))
        case_sensitive = params.get("case_sensitive", "true").lower() == "true"

        if not pattern:
            return ToolResult(ok=False, error="pattern is required")

        # 路径安全检查
        safe_path = self._resolve_safe(search_path)
        if safe_path is None:
            return ToolResult(ok=False, error="path escapes workspace")

        if not safe_path.exists():
            return ToolResult(ok=False, error=f"path not found: {search_path}")

        try:
            # 编译正则
            flags = 0 if case_sensitive else re.IGNORECASE
            try:
                regex = re.compile(pattern, flags)
            except re.error as e:
                return ToolResult(ok=False, error=f"invalid regex pattern: {e}")

            matches = []

            # 搜索文件
            if safe_path.is_file():
                files_to_search = [safe_path]
            else:
                # 递归搜索目录
                files_to_search = [
                    f for f in safe_path.rglob("*")
                    if f.is_file() and self._should_search_file(f, glob_pattern)
                ]

            for filepath in files_to_search:
                try:
                    content = filepath.read_text(encoding="utf-8", errors="ignore")
                    lines = content.splitlines()

                    file_matches = []
                    for line_num, line in enumerate(lines, start=1):
                        if regex.search(line):
                            file_matches.append({
                                "line": line_num,
                                "content": line,
                                "context_before": lines[max(0, line_num - context_lines - 1):line_num - 1],
                                "context_after": lines[line_num:line_num + context_lines],
                            })

                    if file_matches:
                        rel_file = filepath.relative_to(self._root)
                        matches.append({
                            "file": str(rel_file),
                            "count": len(file_matches),
                            "matches": file_matches,
                        })

                except Exception as e:
                    logger.warning("Failed to read %s: %s", filepath, e)
                    continue

            # 根据 output_mode 格式化输出
            total_matches = sum(m["count"] for m in matches)

            if output_mode == "files":
                # 仅返回匹配的文件列表
                result = {
                    "files": [m["file"] for m in matches],
                    "total_files": len(matches),
                }
            elif output_mode == "count":
                # 仅返回计数
                result = {
                    "total_matches": total_matches,
                    "files": len(matches),
                }
            else:
                # content 模式：返回详细信息
                result = {
                    "total_matches": total_matches,
                    "files": len(matches),
                    "matches": matches,
                }

            logger.info(
                "Grep search completed: pattern=%s, matches=%d, files=%d",
                pattern, total_matches, len(matches)
            )

            return ToolResult(ok=True, data=result)

        except Exception as e:
            logger.exception("Grep search failed")
            return ToolResult(ok=False, error=str(e))
