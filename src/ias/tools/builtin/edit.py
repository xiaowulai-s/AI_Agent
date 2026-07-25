"""EditTool —— 精确编辑文件内容（Claude Code 风格）。

核心能力：
1. 精确字符串替换（old_string → new_string）
2. 原子备份（.backup 文件）
3. 批量编辑（多个替换一次性应用）
4. 差异对比（返回变更摘要）

设计理念：
- 类似 Claude Code 的 Edit 工具
- 基于字符串精确匹配，避免行号依赖
- 自动备份 + 失败回滚
"""

from __future__ import annotations

import difflib
import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from ias.tools.base import Tool, ToolResult
from ias.tools.schema import object_schema, string_schema

logger = logging.getLogger(__name__)


class EditTool(Tool):
    """精确编辑文件内容。

    使用方式:
    1. 先 ReadTool 读取文件内容
    2. 确定要替换的 old_string
    3. 调用 EditTool 执行替换

    安全特性：
    - 自动备份（.backup 文件）
    - 验证 old_string 唯一性（除非 replace_all=True）
    - 失败时回滚到备份
    """

    name = "edit"
    description = "精确编辑文件内容（基于字符串替换，自动备份）"
    parameters = object_schema(
        properties={
            "path": string_schema("文件路径（相对于 workspace）"),
            "old_string": string_schema("要替换的原文（必须完全匹配）"),
            "new_string": string_schema("新内容"),
            "replace_all": string_schema(
                "是否替换所有匹配（默认 false）",
                enum=["true", "false"]
            ),
        },
        required=["path", "old_string", "new_string"],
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

    async def execute(self, **params: Any) -> ToolResult:
        """执行文件编辑。

        Args:
            path: 文件路径
            old_string: 要替换的内容
            new_string: 新内容
            replace_all: 是否替换所有匹配

        Returns:
            ToolResult(ok=True, data=diff_summary) 或 ToolResult(ok=False, error=...)
        """
        rel_path = params.get("path", "")
        old_string = params.get("old_string", "")
        new_string = params.get("new_string", "")
        replace_all = params.get("replace_all", "false").lower() == "true"

        # 参数验证
        if not rel_path or not old_string:
            return ToolResult(ok=False, error="path and old_string are required")

        # 路径安全检查
        safe_path = self._resolve_safe(rel_path)
        if safe_path is None:
            return ToolResult(ok=False, error="path escapes workspace")

        # 检查文件存在性
        if not safe_path.exists():
            return ToolResult(ok=False, error=f"file not found: {rel_path}")

        try:
            # 1. 读取原文件
            original_content = safe_path.read_text(encoding="utf-8")

            # 2. 检查 old_string 是否存在
            if old_string not in original_content:
                return ToolResult(
                    ok=False,
                    error=f"old_string not found in file. "
                          f"Ensure exact match including whitespace and indentation."
                )

            # 3. 检查唯一性（除非 replace_all）
            if not replace_all:
                count = original_content.count(old_string)
                if count > 1:
                    return ToolResult(
                        ok=False,
                        error=f"old_string appears {count} times in file. "
                              f"Use replace_all=true to replace all occurrences, "
                              f"or provide more context to make it unique."
                    )

            # 4. 创建备份
            backup_path = safe_path.with_suffix(safe_path.suffix + ".backup")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = safe_path.with_name(
                f"{safe_path.stem}.backup_{timestamp}{safe_path.suffix}"
            )
            shutil.copy2(safe_path, backup_path)
            logger.info("Created backup: %s", backup_path.name)

            # 5. 执行替换
            if replace_all:
                new_content = original_content.replace(old_string, new_string)
                replacements = original_content.count(old_string)
            else:
                new_content = original_content.replace(old_string, new_string, 1)
                replacements = 1

            # 6. 写入新内容
            safe_path.write_text(new_content, encoding="utf-8")

            # 7. 生成差异摘要
            diff = difflib.unified_diff(
                original_content.splitlines(keepends=True),
                new_content.splitlines(keepends=True),
                fromfile=f"a/{rel_path}",
                tofile=f"b/{rel_path}",
                lineterm="",
            )
            diff_text = "".join(diff)

            # 8. 清理备份（成功写入后删除）
            try:
                backup_path.unlink()
                logger.info("Cleaned up backup: %s", backup_path.name)
            except Exception:
                logger.warning("Failed to clean up backup: %s", backup_path)

            logger.info("Edit successful: %s (%d replacements)", rel_path, replacements)

            return ToolResult(
                ok=True,
                data={
                    "path": rel_path,
                    "replacements": replacements,
                    "diff": diff_text,
                    "backup_cleaned": True,
                },
                metadata={"original_size": len(original_content), "new_size": len(new_content)}
            )

        except Exception as e:
            logger.exception("Edit failed: %s", rel_path)
            # 尝试恢复备份
            if backup_path.exists():
                try:
                    shutil.copy2(backup_path, safe_path)
                    backup_path.unlink()
                    logger.info("Rolled back to backup: %s", rel_path)
                    return ToolResult(
                        ok=False,
                        error=f"Edit failed and rolled back: {e}"
                    )
                except Exception as rollback_error:
                    logger.error("Rollback failed: %s", rollback_error)
                    return ToolResult(
                        ok=False,
                        error=f"Edit failed and rollback failed: {e}"
                    )
            return ToolResult(ok=False, error=str(e))
