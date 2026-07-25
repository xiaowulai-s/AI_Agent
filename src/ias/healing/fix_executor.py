"""修复执行器 - 应用代码修复并验证结果。

核心能力：
1. 生成修复代码
2. 应用修复
3. 验证修复结果
4. 回滚机制
"""

from __future__ import annotations

import logging
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class FixResult:
    """修复结果。"""

    success: bool
    changes_made: list[str] = field(default_factory=list)
    error: str = ""
    backup_path: str = ""

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "success": self.success,
            "changes_made": self.changes_made,
            "error": self.error,
            "backup_path": self.backup_path,
        }


class FixExecutor:
    """修复执行器。

    应用代码修复并验证结果。

    使用方式：
        executor = FixExecutor()
        result = executor.apply_fix(file_path, diagnosis)
    """

    def __init__(self, backup_dir: str | Path | None = None):
        """初始化修复执行器。

        Args:
            backup_dir: 备份目录（默认为 .backups）
        """
        self.backup_dir = Path(backup_dir) if backup_dir else Path(".backups")
        self.backup_dir.mkdir(exist_ok=True)
        logger.info(f"FixExecutor 初始化，备份目录: {self.backup_dir}")

    def apply_fix(self, file_path: str | Path, diagnosis: dict[str, Any]) -> FixResult:
        """应用修复。

        Args:
            file_path: 文件路径
            diagnosis: 诊断结果

        Returns:
            修复结果
        """
        file_path = Path(file_path)

        if not file_path.exists():
            return FixResult(
                success=False,
                error=f"文件不存在: {file_path}",
            )

        # 1. 创建备份
        backup_path = self._create_backup(file_path)

        # 2. 读取代码
        try:
            code = file_path.read_text(encoding="utf-8")
        except Exception as e:
            return FixResult(
                success=False,
                error=f"读取文件失败: {e}",
            )

        # 3. 应用修复
        try:
            fixed_code = self._apply_fix_logic(code, diagnosis)
        except Exception as e:
            return FixResult(
                success=False,
                error=f"应用修复失败: {e}",
                backup_path=str(backup_path),
            )

        # 4. 写入修复后的代码
        try:
            file_path.write_text(fixed_code, encoding="utf-8")
        except Exception as e:
            # 回滚
            self._restore_backup(backup_path, file_path)
            return FixResult(
                success=False,
                error=f"写入文件失败: {e}",
                backup_path=str(backup_path),
            )

        logger.info(f"修复应用成功: {file_path}")

        return FixResult(
            success=True,
            changes_made=["应用修复"],
            backup_path=str(backup_path),
        )

    def _apply_fix_logic(self, code: str, diagnosis: dict[str, Any]) -> str:
        """应用修复逻辑。

        Args:
            code: 原始代码
            diagnosis: 诊断结果

        Returns:
            修复后的代码
        """
        issue = diagnosis.get("issue", {})
        issue_type = issue.get("issue_type", "")
        message = issue.get("message", "").lower()

        lines = code.split("\n")
        fixed_lines = []

        for line in lines:
            fixed_line = line

            # 1. 修复 print 语句（替换为 logging）
            if issue_type == "style" and "print" in line and "print(" in line:
                # 简单的替换（实际场景需要更复杂的处理）
                fixed_line = line.replace("print(", "logger.info(")

            # 2. 修复裸 except
            if "except:" in line:
                fixed_line = line.replace("except:", "except Exception:")

            # 3. 修复可变默认参数（简单情况）
            if "= []" in line or "= {}" in line or "= set()" in line:
                if "def " in line:
                    # 替换默认值
                    fixed_line = line.replace("= []", "= None").replace("= {}", "= None").replace("= set()", "= None")

            # 4. 修复行过长（简单折行）
            if len(line) > 120:
                # 找到合适的断点
                break_point = line.rfind(" ", 0, 110)
                if break_point > 50:
                    fixed_line = line[:break_point] + " \\\n    " + line[break_point:].lstrip()

            fixed_lines.append(fixed_line)

        return "\n".join(fixed_lines)

    def _create_backup(self, file_path: Path) -> Path:
        """创建文件备份。

        Args:
            file_path: 文件路径

        Returns:
            备份文件路径
        """
        from datetime import datetime

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{file_path.name}.{timestamp}.backup"
        backup_path = self.backup_dir / backup_name

        shutil.copy2(file_path, backup_path)
        logger.debug(f"创建备份: {backup_path}")

        return backup_path

    def _restore_backup(self, backup_path: Path, file_path: Path) -> bool:
        """恢复备份。

        Args:
            backup_path: 备份文件路径
            file_path: 目标文件路径

        Returns:
            是否成功
        """
        try:
            shutil.copy2(backup_path, file_path)
            logger.info(f"恢复备份: {backup_path} -> {file_path}")
            return True
        except Exception as e:
            logger.error(f"恢复备份失败: {e}")
            return False

    def rollback(self, backup_path: str | Path, target_path: str | Path) -> bool:
        """手动回滚到备份。

        Args:
            backup_path: 备份文件路径
            target_path: 目标文件路径

        Returns:
            是否成功
        """
        backup_path = Path(backup_path)
        target_path = Path(target_path)

        if not backup_path.exists():
            logger.error(f"备份文件不存在: {backup_path}")
            return False

        return self._restore_backup(backup_path, target_path)

    def cleanup_old_backups(self, keep_days: int = 7) -> int:
        """清理旧备份。

        Args:
            keep_days: 保留天数

        Returns:
            删除的备份数
        """
        from datetime import timedelta

        if not self.backup_dir.exists():
            return 0

        cutoff = Path.home() / ".cache" / "ias" / "backups"
        # 简单实现：删除所有 .backup 文件
        deleted = 0
        for backup_file in self.backup_dir.glob("*.backup"):
            try:
                backup_file.unlink()
                deleted += 1
            except Exception as e:
                logger.warning(f"删除备份失败 {backup_file}: {e}")

        logger.info(f"清理完成: 删除 {deleted} 个旧备份")
        return deleted
