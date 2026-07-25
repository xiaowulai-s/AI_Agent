"""版本对比工具 (Version Comparator)

支持对比不同版本的代码差异，生成 unified diff。

功能：
- Git 版本对比
- 文件级差异对比
- Unified diff 生成
- 版本历史查询
"""

from __future__ import annotations

import difflib
import logging
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class DiffHunk:
    """差异块数据结构。"""

    old_start: int
    old_count: int
    new_start: int
    new_count: int
    lines: list[str]

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "old_start": self.old_start,
            "old_count": self.old_count,
            "new_start": self.new_start,
            "new_count": self.new_count,
            "lines": self.lines,
        }


@dataclass
class FileDiff:
    """文件差异数据结构。"""

    old_path: str
    new_path: str
    hunks: list[DiffHunk]
    is_new_file: bool = False
    is_deleted_file: bool = False
    is_binary: bool = False

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "old_path": self.old_path,
            "new_path": self.new_path,
            "hunks": [h.to_dict() for h in self.hunks],
            "is_new_file": self.is_new_file,
            "is_deleted_file": self.is_deleted_file,
            "is_binary": self.is_binary,
        }


class VersionComparator:
    """版本对比器。

    支持对比不同版本的代码差异。

    使用方式：
        comparator = VersionComparator()
        diff = comparator.compare("v1.0", "v1.1", "main.py")
        unified_diff = diff.to_unified_diff()
    """

    def __init__(self, repo_path: str | Path | None = None):
        """初始化对比器。

        Args:
            repo_path: Git 仓库路径，默认为当前目录
        """
        self.repo_path = Path(repo_path) if repo_path else Path.cwd()
        logger.info(f"VersionComparator 初始化，仓库路径: {self.repo_path}")

    def _run_git(self, *args: str) -> str:
        """运行 Git 命令。

        Args:
            args: Git 命令参数

        Returns:
            命令输出

        Raises:
            RuntimeError: Git 命令执行失败
        """
        try:
            result = subprocess.run(
                ["git"] + list(args),
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True,
                timeout=30,
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            logger.error(f"Git 命令失败: git {' '.join(args)}, 错误: {e.stderr}")
            raise RuntimeError(f"Git 命令失败: {e.stderr}") from e
        except subprocess.TimeoutExpired:
            logger.error(f"Git 命令超时: git {' '.join(args)}")
            raise RuntimeError("Git 命令超时") from None

    def list_versions(self, limit: int = 20) -> list[str]:
        """列出最近的版本标签。

        Args:
            limit: 返回的最大数量

        Returns:
            版本标签列表
        """
        try:
            output = self._run_git("tag", "--sort=-version:refname")
            if not output:
                return []
            tags = output.split("\n")
            return [t for t in tags if t.strip()][:limit]
        except RuntimeError:
            logger.warning("无法获取版本标签列表")
            return []

    def get_file_content(self, version: str, file_path: str) -> str | None:
        """获取指定版本的文件内容。

        Args:
            version: 版本标签或 commit hash
            file_path: 文件路径（相对于仓库根目录）

        Returns:
            文件内容，如果文件不存在则返回 None
        """
        try:
            content = self._run_git("show", f"{version}:{file_path}")
            return content
        except RuntimeError:
            logger.warning(f"文件不存在: {version}:{file_path}")
            return None

    def compare_files(
        self,
        old_content: str,
        new_content: str,
        old_path: str = "old",
        new_path: str = "new",
    ) -> FileDiff:
        """对比两个文件内容。

        Args:
            old_content: 旧版本内容
            new_content: 新版本内容
            old_path: 旧文件路径（用于显示）
            new_path: 新文件路径（用于显示）

        Returns:
            文件差异
        """
        # 生成 unified diff
        old_lines = old_content.splitlines(keepends=True)
        new_lines = new_content.splitlines(keepends=True)

        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=old_path,
            tofile=new_path,
            n=3,  # 上下文行数
        )

        # 解析 diff
        hunks = []
        current_hunk = None

        for line in diff:
            if line.startswith("---"):
                continue
            elif line.startswith("+++"):
                continue
            elif line.startswith("@@"):
                # 解析 hunk header
                # @@ -old_start,old_count +new_start,new_count @@
                parts = line.split("@@")[1].strip().split()
                old_part = parts[0][1:]  # 移除 '-' 前缀
                new_part = parts[1][1:]  # 移除 '+' 前缀

                old_start = int(old_part.split(",")[0])
                old_count = int(old_part.split(",")[1]) if "," in old_part else 1
                new_start = int(new_part.split(",")[0])
                new_count = int(new_part.split(",")[1]) if "," in new_part else 1

                if current_hunk:
                    hunks.append(current_hunk)

                current_hunk = DiffHunk(
                    old_start=old_start,
                    old_count=old_count,
                    new_start=new_start,
                    new_count=new_count,
                    lines=[],
                )
            elif current_hunk is not None:
                current_hunk.lines.append(line)

        if current_hunk:
            hunks.append(current_hunk)

        return FileDiff(
            old_path=old_path,
            new_path=new_path,
            hunks=hunks,
        )

    def compare(
        self,
        old_version: str,
        new_version: str,
        file_path: str,
    ) -> FileDiff:
        """对比两个版本的文件。

        Args:
            old_version: 旧版本标签或 commit hash
            new_version: 新版本标签或 commit hash
            file_path: 文件路径（相对于仓库根目录）

        Returns:
            文件差异

        Raises:
            RuntimeError: 对比失败
        """
        logger.info(f"对比版本: {old_version} -> {new_version}, 文件: {file_path}")

        # 获取两个版本的文件内容
        old_content = self.get_file_content(old_version, file_path)
        new_content = self.get_file_content(new_version, file_path)

        # 检查文件状态
        if old_content is None and new_content is not None:
            # 新文件
            return FileDiff(
                old_path=file_path,
                new_path=file_path,
                hunks=[],
                is_new_file=True,
            )

        if old_content is not None and new_content is None:
            # 删除的文件
            return FileDiff(
                old_path=file_path,
                new_path=file_path,
                hunks=[],
                is_deleted_file=True,
            )

        if old_content is None and new_content is None:
            raise RuntimeError(f"文件在两个版本中都不存在: {file_path}")

        # 对比内容
        return self.compare_files(old_content, new_content, file_path, file_path)

    def compare_branch(
        self,
        base_branch: str,
        target_branch: str,
        file_path: str | None = None,
    ) -> list[FileDiff]:
        """对比两个分支的差异。

        Args:
            base_branch: 基础分支
            target_branch: 目标分支
            file_path: 可选，指定对比的文件

        Returns:
            文件差异列表
        """
        logger.info(f"对比分支: {base_branch} -> {target_branch}")

        try:
            # 使用 git diff 获取差异
            cmd = ["diff", f"{base_branch}..{target_branch}"]
            if file_path:
                cmd.append("--")
                cmd.append(file_path)

            diff_output = self._run_git(*cmd)

            if not diff_output:
                return []

            # 解析 diff output
            return self._parse_git_diff(diff_output)

        except RuntimeError as e:
            logger.error(f"分支对比失败: {e}")
            return []

    def _parse_git_diff(self, diff_output: str) -> list[FileDiff]:
        """解析 git diff 输出。

        Args:
            diff_output: git diff 输出

        Returns:
            文件差异列表
        """
        file_diffs: list[FileDiff] = []
        lines = diff_output.splitlines(keepends=True)

        current_file_diff: FileDiff | None = None
        current_hunk: DiffHunk | None = None
        old_path: str | None = None
        new_path: str | None = None

        i = 0
        while i < len(lines):
            line = lines[i].rstrip("\n\r")

            # 解析文件头
            if line.startswith("diff --git "):
                # 保存上一个文件
                if current_file_diff is not None:
                    file_diffs.append(current_file_diff)

                # 解析文件路径
                # 格式: diff --git a/path b/path
                parts = line.split(" ")
                if len(parts) >= 3:
                    old_path = parts[2][2:] if parts[2].startswith("a/") else parts[2]
                    new_path = parts[3][2:] if len(parts) > 3 and parts[3].startswith("b/") else (parts[3] if len(parts) > 3 else old_path)
                else:
                    old_path = "unknown"
                    new_path = "unknown"

                current_file_diff = FileDiff(
                    old_path=old_path,
                    new_path=new_path,
                    hunks=[],
                )
                current_hunk = None

            elif line.startswith("--- ") and current_file_diff:
                # --- a/path 或 --- /dev/null
                path = line[4:].strip()
                if path != "/dev/null":
                    old_path = path[2:] if path.startswith("a/") else path
                    current_file_diff.old_path = old_path

            elif line.startswith("+++ ") and current_file_diff:
                # +++ b/path 或 +++ /dev/null
                path = line[4:].strip()
                if path != "/dev/null":
                    new_path = path[2:] if path.startswith("b/") else path
                    current_file_diff.new_path = new_path

            elif line.startswith("new file mode ") and current_file_diff:
                current_file_diff.is_new_file = True

            elif line.startswith("deleted file mode ") and current_file_diff:
                current_file_diff.is_deleted_file = True

            elif line.startswith("Binary files ") and current_file_diff:
                # 二进制文件
                current_file_diff.is_binary = True

            elif line.startswith("@@") and current_file_diff:
                # 解析 hunk header
                # @@ -old_start,old_count +new_start,new_count @@
                hunk_parts = line.split("@@")[1].strip().split()

                old_start = 0
                old_count = 1
                new_start = 0
                new_count = 1

                if len(hunk_parts) >= 1:
                    old_part = hunk_parts[0][1:]  # 移除 '-' 前缀
                    if "," in old_part:
                        old_start, old_count = map(int, old_part.split(","))
                    else:
                        old_start = int(old_part)

                if len(hunk_parts) >= 2:
                    new_part = hunk_parts[1][1:]  # 移除 '+' 前缀
                    if "," in new_part:
                        new_start, new_count = map(int, new_part.split(","))
                    else:
                        new_start = int(new_part)

                if current_hunk:
                    current_file_diff.hunks.append(current_hunk)

                current_hunk = DiffHunk(
                    old_start=old_start,
                    old_count=old_count,
                    new_start=new_start,
                    new_count=new_count,
                    lines=[],
                )

            elif current_hunk is not None:
                # 添加到当前 hunk
                current_hunk.lines.append(line)

            i += 1

        # 添加最后一个 hunk 和文件
        if current_hunk and current_file_diff:
            current_file_diff.hunks.append(current_hunk)

        if current_file_diff:
            file_diffs.append(current_file_diff)

        return file_diffs

    def to_unified_diff(self, file_diff: FileDiff) -> str:
        """转换为 unified diff 格式字符串。

        Args:
            file_diff: 文件差异

        Returns:
            Unified diff 字符串
        """
        lines = []

        if file_diff.is_new_file:
            lines.append(f"new file mode 100644")
            lines.append(f"--- /dev/null")
            lines.append(f"+++ b/{file_diff.new_path}")
        elif file_diff.is_deleted_file:
            lines.append(f"deleted file mode 100644")
            lines.append(f"--- a/{file_diff.old_path}")
            lines.append(f"+++ /dev/null")
        else:
            lines.append(f"--- a/{file_diff.old_path}")
            lines.append(f"+++ b/{file_diff.new_path}")

        for hunk in file_diff.hunks:
            lines.append(
                f"@@ -{hunk.old_start},{hunk.old_count} +{hunk.new_start},{hunk.new_count} @@"
            )
            lines.extend(hunk.lines)

        return "\n".join(lines)

    def get_diff_statistics(self, file_diff: FileDiff) -> dict[str, int]:
        """获取差异统计信息。

        Args:
            file_diff: 文件差异

        Returns:
            统计信息（增加/删除/修改行数）
        """
        additions = 0
        deletions = 0

        for hunk in file_diff.hunks:
            for line in hunk.lines:
                if line.startswith("+") and not line.startswith("+++"):
                    additions += 1
                elif line.startswith("-") and not line.startswith("---"):
                    deletions += 1

        return {
            "additions": additions,
            "deletions": deletions,
            "changes": additions + deletions,
        }
