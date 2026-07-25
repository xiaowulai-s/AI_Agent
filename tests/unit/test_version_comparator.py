"""版本对比工具测试。"""

from __future__ import annotations

import pytest

from ias.tools.builtin.version_comparator import (
    VersionComparator,
    FileDiff,
    DiffHunk,
)


class TestVersionComparator:
    """版本对比器测试。"""

    @pytest.fixture
    def comparator(self, tmp_path: Path) -> VersionComparator:
        """创建版本对比器。"""
        # 初始化 Git 仓库
        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=tmp_path, check=True)

        return VersionComparator(tmp_path)

    def test_compare_new_file(self, comparator: VersionComparator):
        """测试对比新文件。"""
        old_content = ""
        new_content = "print('Hello')\n"

        diff = comparator.compare_files(old_content, new_content, "test.py", "test.py")

        assert not diff.is_new_file  # 通过 compare_files 不是新文件标志
        assert len(diff.hunks) > 0

    def test_compare_deleted_file(self, comparator: VersionComparator):
        """测试对比删除的文件。"""
        old_content = "print('Hello')\n"
        new_content = ""

        diff = comparator.compare_files(old_content, new_content, "test.py", "test.py")

        assert not diff.is_deleted_file
        assert len(diff.hunks) > 0

    def test_compare_identical_files(self, comparator: VersionComparator):
        """测试对比相同文件。"""
        content = "print('Hello')\n"

        diff = comparator.compare_files(content, content, "test.py", "test.py")

        assert len(diff.hunks) == 0

    def test_compare_with_modifications(self, comparator: VersionComparator):
        """测试对比有修改的文件。"""
        old_content = "line1\nline2\nline3\n"
        new_content = "line1\nline2_modified\nline4\n"

        diff = comparator.compare_files(old_content, new_content, "test.txt", "test.txt")

        assert len(diff.hunks) > 0

    def test_to_unified_diff(self, comparator: VersionComparator):
        """测试生成 unified diff。"""
        old_content = "line1\nline2\n"
        new_content = "line1\nline3\n"

        diff = comparator.compare_files(old_content, new_content, "test.txt", "test.txt")
        unified = comparator.to_unified_diff(diff)

        assert "--- a/test.txt" in unified
        assert "+++ b/test.txt" in unified
        assert "@@" in unified

    def test_get_diff_statistics(self, comparator: VersionComparator):
        """测试差异统计。"""
        old_content = "line1\nline2\nline3\n"
        new_content = "line1\nline2_modified\nline4\n"

        diff = comparator.compare_files(old_content, new_content)
        stats = comparator.get_diff_statistics(diff)

        assert "additions" in stats
        assert "deletions" in stats
        assert "changes" in stats
        assert stats["additions"] >= 0
        assert stats["deletions"] >= 0

    def test_diff_hunk_to_dict(self):
        """测试 DiffHunk 字典转换。"""
        hunk = DiffHunk(
            old_start=1,
            old_count=2,
            new_start=1,
            new_count=2,
            lines=["-line1\n", "+line1_modified\n"],
        )

        data = hunk.to_dict()

        assert data["old_start"] == 1
        assert data["old_count"] == 2
        assert len(data["lines"]) == 2

    def test_file_diff_to_dict(self):
        """测试 FileDiff 字典转换。"""
        hunk = DiffHunk(
            old_start=1,
            old_count=1,
            new_start=1,
            new_count=1,
            lines=["-old\n", "+new\n"],
        )

        diff = FileDiff(
            old_path="old.py",
            new_path="new.py",
            hunks=[hunk],
        )

        data = diff.to_dict()

        assert data["old_path"] == "old.py"
        assert data["new_path"] == "new.py"
        assert len(data["hunks"]) == 1


class TestVersionComparatorWithGit:
    """需要 Git 仓库的测试。"""

    def test_list_versions_empty_repo(self, tmp_path: Path):
        """测试空仓库的版本列表。"""
        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)

        comparator = VersionComparator(tmp_path)
        versions = comparator.list_versions()

        assert isinstance(versions, list)

    def test_get_file_content_nonexistent(self, tmp_path: Path):
        """测试获取不存在的文件。"""
        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, check=True)

        # 创建一个文件并提交
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
        subprocess.run(["git", "commit", "-m", "initial"], cwd=tmp_path, check=True)

        comparator = VersionComparator(tmp_path)
        content = comparator.get_file_content("HEAD", "nonexistent.txt")

        assert content is None

    def test_compare_with_commits(self, tmp_path: Path):
        """测试对比两个提交。"""
        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, check=True)

        # 第一次提交
        file1 = tmp_path / "file1.txt"
        file1.write_text("version1\n")
        subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
        subprocess.run(["git", "commit", "-m", "v1"], cwd=tmp_path, check=True)

        # 第二次提交
        file1.write_text("version2\n")
        subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
        subprocess.run(["git", "commit", "-m", "v2"], cwd=tmp_path, check=True)

        comparator = VersionComparator(tmp_path)
        diff = comparator.compare("HEAD~1", "HEAD", "file1.txt")

        assert len(diff.hunks) > 0
        stats = comparator.get_diff_statistics(diff)
        assert stats["changes"] > 0


class TestParseGitDiff:
    """测试 _parse_git_diff 方法。"""

    def test_parse_simple_modification(self):
        """测试解析简单修改。"""
        comparator = VersionComparator()

        diff_output = """diff --git a/file.py b/file.py
--- a/file.py
+++ b/file.py
@@ -1,3 +1,3 @@
 line1
-line2
+line2_modified
 line3
"""

        results = comparator._parse_git_diff(diff_output)

        assert len(results) == 1
        file_diff = results[0]
        assert file_diff.old_path == "file.py"
        assert file_diff.new_path == "file.py"
        assert len(file_diff.hunks) == 1
        assert not file_diff.is_new_file
        assert not file_diff.is_deleted_file

    def test_parse_new_file(self):
        """测试解析新文件。"""
        comparator = VersionComparator()

        diff_output = """diff --git a/new_file.py b/new_file.py
new file mode 100644
--- /dev/null
+++ b/new_file.py
@@ -0,0 +1,3 @@
+line1
+line2
+line3
"""

        results = comparator._parse_git_diff(diff_output)

        assert len(results) == 1
        file_diff = results[0]
        assert file_diff.is_new_file
        assert file_diff.old_path == "new_file.py"
        assert file_diff.new_path == "new_file.py"
        assert len(file_diff.hunks) == 1

    def test_parse_deleted_file(self):
        """测试解析删除的文件。"""
        comparator = VersionComparator()

        diff_output = """diff --git a/old_file.py b/old_file.py
deleted file mode 100644
--- a/old_file.py
+++ /dev/null
@@ -1,3 +0,0 @@
-line1
-line2
-line3
"""

        results = comparator._parse_git_diff(diff_output)

        assert len(results) == 1
        file_diff = results[0]
        assert file_diff.is_deleted_file
        assert file_diff.old_path == "old_file.py"
        assert file_diff.new_path == "old_file.py"

    def test_parse_multiple_files(self):
        """测试解析多个文件。"""
        comparator = VersionComparator()

        diff_output = """diff --git a/file1.py b/file1.py
--- a/file1.py
+++ b/file1.py
@@ -1,2 +1,2 @@
 line1
-line2
+line2_modified
diff --git a/file2.py b/file2.py
--- a/file2.py
+++ b/file2.py
@@ -1,3 +1,3 @@
 line1
-line2
+line2_modified
 line3
"""

        results = comparator._parse_git_diff(diff_output)

        assert len(results) == 2
        assert results[0].new_path == "file1.py"
        assert results[1].new_path == "file2.py"

    def test_parse_renamed_file(self):
        """测试解析重命名的文件。"""
        comparator = VersionComparator()

        diff_output = """diff --git a/old_name.py b/new_name.py
similarity index 100%
rename from old_name.py
rename to new_name.py
"""

        results = comparator._parse_git_diff(diff_output)

        assert len(results) == 1
        file_diff = results[0]
        assert file_diff.old_path == "old_name.py"
        assert file_diff.new_path == "new_name.py"

    def test_parse_binary_file(self):
        """测试解析二进制文件。"""
        comparator = VersionComparator()

        diff_output = """diff --git a/image.png b/image.png
Binary files /dev/null and b/image.png differ
"""

        results = comparator._parse_git_diff(diff_output)

        assert len(results) == 1
        file_diff = results[0]
        assert file_diff.is_binary

    def test_parse_multiple_hunks(self):
        """测试解析多个 hunk。"""
        comparator = VersionComparator()

        diff_output = """diff --git a/file.py b/file.py
--- a/file.py
+++ b/file.py
@@ -1,3 +1,3 @@
 line1
-line2
+line2_modified
 line3
@@ -10,3 +10,3 @@
 line10
-line11
+line11_modified
 line12
"""

        results = comparator._parse_git_diff(diff_output)

        assert len(results) == 1
        file_diff = results[0]
        assert len(file_diff.hunks) == 2

    def test_parse_empty_diff(self):
        """测试解析空 diff。"""
        comparator = VersionComparator()

        results = comparator._parse_git_diff("")

        assert len(results) == 0

    def test_parse_no_changes(self):
        """测试解析无变化的 diff。"""
        comparator = VersionComparator()

        diff_output = ""

        results = comparator._parse_git_diff(diff_output)

        assert len(results) == 0
