"""EditTool 单元测试。"""

from __future__ import annotations

import pytest

from ias.tools.builtin.edit import EditTool


class TestEditTool:
    """EditTool 测试套件。"""

    @pytest.fixture
    def tool(self, tmp_path):
        """创建测试用的 EditTool。"""
        return EditTool(tmp_path)

    @pytest.fixture
    def sample_file(self, tmp_path):
        """创建测试文件。"""
        file_path = tmp_path / "test.txt"
        file_path.write_text("Hello World\nThis is a test file.\nHello again.")
        return file_path

    @pytest.mark.asyncio
    async def test_simple_replacement(self, tool, sample_file):
        """测试简单替换。"""
        result = await tool.execute(
            path="test.txt",
            old_string="World",
            new_string="Universe"
        )
        assert result.ok is True
        assert result.data["replacements"] == 1
        assert "Universe" in sample_file.read_text()

    @pytest.mark.asyncio
    async def test_replace_all(self, tool, sample_file):
        """测试批量替换。"""
        result = await tool.execute(
            path="test.txt",
            old_string="Hello",
            new_string="Hi",
            replace_all="true"
        )
        assert result.ok is True
        assert result.data["replacements"] == 2

        content = sample_file.read_text()
        assert "Hi World" in content
        assert "Hi again." in content

    @pytest.mark.asyncio
    async def test_non_unique_string_fails(self, tool, sample_file):
        """测试非唯一字符串替换失败。"""
        result = await tool.execute(
            path="test.txt",
            old_string="Hello",
            new_string="Hi"
        )
        assert result.ok is False
        assert "appears 2 times" in result.error
        assert "replace_all" in result.error

    @pytest.mark.asyncio
    async def test_string_not_found(self, tool, sample_file):
        """测试字符串不存在。"""
        result = await tool.execute(
            path="test.txt",
            old_string="NotFound",
            new_string="Something"
        )
        assert result.ok is False
        assert "not found" in result.error.lower()

    @pytest.mark.asyncio
    async def test_file_not_found(self, tool):
        """测试文件不存在。"""
        result = await tool.execute(
            path="nonexistent.txt",
            old_string="test",
            new_string="foo"
        )
        assert result.ok is False
        assert "not found" in result.error.lower()

    @pytest.mark.asyncio
    async def test_empty_path(self, tool):
        """测试空路径。"""
        result = await tool.execute(
            path="",
            old_string="test",
            new_string="foo"
        )
        assert result.ok is False

    @pytest.mark.asyncio
    async def test_empty_old_string(self, tool, sample_file):
        """测试空 old_string。"""
        result = await tool.execute(
            path="test.txt",
            old_string="",
            new_string="foo"
        )
        assert result.ok is False
        assert "required" in result.error.lower()

    @pytest.mark.asyncio
    async def test_backup_created_and_cleaned(self, tool, sample_file, tmp_path):
        """测试备份创建和清理。"""
        original_content = sample_file.read_text()

        result = await tool.execute(
            path="test.txt",
            old_string="World",
            new_string="Universe"
        )
        assert result.ok is True

        # 备份应该已清理
        backup_files = list(tmp_path.glob("*.backup*"))
        assert len(backup_files) == 0

    @pytest.mark.asyncio
    async def test_diff_generated(self, tool, sample_file):
        """测试 diff 生成。"""
        result = await tool.execute(
            path="test.txt",
            old_string="World",
            new_string="Universe"
        )
        assert result.ok is True
        assert "diff" in result.data
        assert "World" in result.data["diff"]
        assert "Universe" in result.data["diff"]

    @pytest.mark.asyncio
    async def test_path_escaping(self, tool, tmp_path):
        """测试路径遍历防护。"""
        # 尝试访问工作区外的文件
        result = await tool.execute(
            path="../../etc/passwd",
            old_string="root",
            new_string="hacked"
        )
        assert result.ok is False
        assert "escapes" in result.error.lower()
