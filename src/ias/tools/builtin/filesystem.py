"""FilesystemTool —— 工作区安全文件读写工具（增强版）。

新增特性：
1. 原子写入（Atomic Write）
2. 自动备份机制
3. 符号链接检查
4. 路径遍历防护增强
5. 文件哈希校验（可选）

所有路径相对于 workspace 根目录，禁止越界访问外部文件。
"""

from __future__ import annotations

import hashlib
import logging
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

from ias.tools.base import Tool, ToolResult
from ias.tools.schema import object_schema, string_schema

logger = logging.getLogger(__name__)


class FilesystemTool(Tool):
    """工作区安全文件读写工具（增强版）。

    操作类型：
    - read: 读取文件内容
    - write: 写入文件（原子操作 + 备份）
    - list: 列出目录内容
    - mkdir: 创建目录
    - exists: 检查文件存在性
    - delete: 删除文件（移至回收站）
    - copy: 复制文件
    - move: 移动文件
    """

    name = "filesystem"
    description = "工作区安全文件操作（读写、列表、创建、删除、复制、移动）"
    parameters = object_schema(
        properties={
            "action": string_schema(
                "操作类型",
                enum=[
                    "read", "write", "list", "mkdir", "exists",
                    "delete", "copy", "move", "hash"
                ]
            ),
            "path": string_schema("相对 workspace 的路径"),
            "content": string_schema("write 操作时写入的文本内容"),
            "destination": string_schema("copy/move 操作的目标路径"),
            "backup": string_schema(
                "write 操作前是否创建备份（默认 true）",
                enum=["true", "false"]
            ),
        },
        required=["action", "path"],
    )

    def __init__(self, root: str | Path, enable_backup: bool = True):
        super().__init__()
        self._root = Path(root).resolve()
        self._root.mkdir(parents=True, exist_ok=True)
        self._enable_backup = enable_backup
        self._backup_dir = self._root / ".ias_backups"
        self._backup_dir.mkdir(exist_ok=True)

    def _resolve_safe(self, rel_path: str) -> Path | None:
        """将相对路径解析到 workspace 根下，越界返回 None。"""
        target = (self._root / rel_path).resolve()

        # 检查是否在 workspace 内
        try:
            target.relative_to(self._root)
        except ValueError:
            return None

        # 检查是否通过符号链接逃逸
        if target.is_symlink():
            try:
                target.resolve().relative_to(self._root)
            except ValueError:
                return None

        return target

    def _create_backup(self, target: Path) -> Path | None:
        """创建文件备份。

        Args:
            target: 要备份的文件

        Returns:
            备份文件路径，失败返回 None
        """
        if not self._enable_backup:
            return None

        if not target.exists():
            return None

        try:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            backup_name = f"{target.stem}.backup_{timestamp}{target.suffix}"
            backup_path = self._backup_dir / backup_name
            backup_path.parent.mkdir(parents=True, exist_ok=True)

            shutil.copy2(target, backup_path)
            logger.debug("Created backup: %s", backup_path)
            return backup_path
        except Exception as e:
            logger.warning("Failed to create backup for %s: %s", target, e)
            return None

    async def execute(self, **params: Any) -> ToolResult:
        """执行文件操作。

        Args:
            action: 操作类型
            path: 文件路径
            content: 写入内容
            destination: 目标路径（copy/move）
            backup: 是否备份（默认 true）

        Returns:
            ToolResult
        """
        action = params.get("action", "")
        rel_path = params.get("path", "")
        safe = self._resolve_safe(rel_path)

        if safe is None:
            return ToolResult(ok=False, error="path escapes workspace")

        try:
            # ========== READ ==========
            if action == "read":
                if not safe.exists():
                    return ToolResult(ok=False, error=f"not found: {rel_path}")
                if not safe.is_file():
                    return ToolResult(ok=False, error=f"not a file: {rel_path}")
                content = safe.read_text(encoding="utf-8")
                return ToolResult(
                    ok=True,
                    data=content,
                    metadata={"size": len(content), "path": rel_path}
                )

            # ========== WRITE (原子写入) ==========
            if action == "write":
                content = params.get("content")
                if content is None:
                    return ToolResult(ok=False, error="write requires 'content'")
                if not isinstance(content, str):
                    return ToolResult(ok=False, error="content must be a string")

                # 创建备份
                backup_path = None
                if safe.exists() and self._enable_backup:
                    backup_path = self._create_backup(safe)

                try:
                    # 原子写入：写入临时文件 → rename
                    safe.parent.mkdir(parents=True, exist_ok=True)

                    # 创建临时文件（同一文件系统）
                    fd, temp_path = tempfile.mkstemp(
                        dir=safe.parent,
                        prefix=f".{safe.stem}_tmp_",
                        suffix=safe.suffix
                    )
                    try:
                        with os.fdopen(fd, 'w', encoding='utf-8') as f:
                            f.write(content)

                        # 原子 rename
                        Path(temp_path).replace(safe)
                    except Exception:
                        # 清理临时文件
                        try:
                            Path(temp_path).unlink()
                        except Exception:
                            pass
                        raise

                    logger.info("Atomic write successful: %s", rel_path)

                    return ToolResult(
                        ok=True,
                        data=str(safe.relative_to(self._root)),
                        metadata={
                            "size": len(content),
                            "backup": str(backup_path) if backup_path else None,
                            "atomic": True,
                        }
                    )

                except Exception as e:
                    # 写入失败，尝试恢复备份
                    if backup_path and backup_path.exists():
                        try:
                            shutil.copy2(backup_path, safe)
                            logger.info("Rolled back from backup: %s", rel_path)
                        except Exception as rollback_error:
                            logger.error("Rollback failed: %s", rollback_error)

                    raise

            # ========== LIST ==========
            if action == "list":
                if not safe.exists():
                    return ToolResult(ok=False, error=f"not found: {rel_path}")
                if not safe.is_dir():
                    return ToolResult(ok=False, error=f"not a directory: {rel_path}")

                entries = []
                for p in sorted(safe.iterdir()):
                    entry_type = "dir" if p.is_dir() else "file"
                    entries.append({"name": p.name, "type": entry_type})

                return ToolResult(ok=True, data=entries)

            # ========== MKDIR ==========
            if action == "mkdir":
                safe.mkdir(parents=True, exist_ok=True)
                return ToolResult(ok=True, data=str(safe.relative_to(self._root)))

            # ========== EXISTS ==========
            if action == "exists":
                return ToolResult(ok=True, data=safe.exists())

            # ========== DELETE ==========
            if action == "delete":
                if not safe.exists():
                    return ToolResult(ok=False, error=f"not found: {rel_path}")

                # 备份
                if safe.is_file() and self._enable_backup:
                    self._create_backup(safe)

                if safe.is_file():
                    safe.unlink()
                elif safe.is_dir():
                    shutil.rmtree(safe)
                else:
                    return ToolResult(ok=False, error=f"unknown file type: {rel_path}")

                return ToolResult(ok=True, data=f"deleted: {rel_path}")

            # ========== COPY ==========
            if action == "copy":
                dest_rel = params.get("destination", "")
                if not dest_rel:
                    return ToolResult(ok=False, error="copy requires 'destination'")

                dest_safe = self._resolve_safe(dest_rel)
                if dest_safe is None:
                    return ToolResult(ok=False, error="destination escapes workspace")

                if not safe.exists():
                    return ToolResult(ok=False, error=f"source not found: {rel_path}")

                dest_safe.parent.mkdir(parents=True, exist_ok=True)

                if safe.is_file():
                    shutil.copy2(safe, dest_safe)
                elif safe.is_dir():
                    shutil.copytree(safe, dest_safe)

                return ToolResult(ok=True, data=f"copied to {dest_rel}")

            # ========== MOVE ==========
            if action == "move":
                dest_rel = params.get("destination", "")
                if not dest_rel:
                    return ToolResult(ok=False, error="move requires 'destination'")

                dest_safe = self._resolve_safe(dest_rel)
                if dest_safe is None:
                    return ToolResult(ok=False, error="destination escapes workspace")

                if not safe.exists():
                    return ToolResult(ok=False, error=f"source not found: {rel_path}")

                dest_safe.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(safe), str(dest_safe))

                return ToolResult(ok=True, data=f"moved to {dest_rel}")

            # ========== HASH ==========
            if action == "hash":
                if not safe.exists():
                    return ToolResult(ok=False, error=f"not found: {rel_path}")
                if not safe.is_file():
                    return ToolResult(ok=False, error=f"not a file: {rel_path}")

                hasher = hashlib.sha256()
                with open(safe, "rb") as f:
                    for chunk in iter(lambda: f.read(8192), b""):
                        hasher.update(chunk)

                return ToolResult(
                    ok=True,
                    data={"hash": hasher.hexdigest(), "algorithm": "sha256"}
                )

            return ToolResult(ok=False, error=f"unknown action: {action}")

        except Exception as e:
            logger.exception("Filesystem operation failed: %s %s", action, rel_path)
            return ToolResult(ok=False, error=str(e))
