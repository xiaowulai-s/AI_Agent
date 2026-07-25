"""GrepTool 单元测试。"""

from __future__ import annotations

import pytest

from ias.tools.builtin.grep import GrepTool


class TestGrepTool:
    """GrepTool 测试套件。"""

    @pytest.fixture
    def tool(self, tmp_path):
        """创建测试用的 GrepTool。"""
        # 创建测试文件
        (tmp_path / "test.py").write_text("def func1():\n    print('Hello')\n\ndef func2():\n    print('World')\n")
        (tmp_path / "test.js").write_text("function test() {\n  console.log('JS');\n}\n")
        return GrepTool(tmp_path)

    @pytest.mark.asyncio
    async def test_basic_search(self, tool):
        """测试基础搜索。"""
        result = await tool.execute(pattern="def func")
        assert result.ok is True
        assert result.data["total_matches"] == 2  # 2 个匹配
        assert result.data["files"] == 1  # 在 1 个文件中

    @pytest.mark.asyncio
    async def test_file_filter(self, tool):
        """测试文件过滤。"""
        result = await tool.execute(pattern="function", glob="*.js")
        assert result.ok is True
        assert result.data["files"] == 1
        assert result.data["total_matches"] == 1

    @pytest.mark.asyncio
    async def test_output_mode_files(self, tool):
        """测试输出模式：files。"""
        result = await tool.execute(pattern="def func", output_mode="files")
        assert result.ok is True
        assert "files" in result.data
        assert "test.py" in result.data["files"]
        assert "matches" not in result.data  # 不应包含详细匹配

    @pytest.mark.asyncio
    async def test_output_mode_count(self, tool):
        """测试输出模式：count。"""
        result = await tool.execute(pattern="def func", output_mode="count")
        assert result.ok is True
        assert result.data["total_matches"] == 2
        assert result.data["files"] == 1  # test.py 有 2 个匹配
        assert "matches" not in result.data

    @pytest.mark.asyncio
    async def test_output_mode_content(self, tool):
        """测试输出模式：content。"""
        result = await tool.execute(pattern="def func", output_mode="content")
        assert result.ok is True
        assert "matches" in result.data
        assert len(result.data["matches"]) == 1  # 1 个文件
        assert result.data["files"] == 1
        assert result.data["matches"][0]["count"] == 2  # 2 个匹配
        assert len(result.data["matches"][0]["matches"]) == 2  # 2 个匹配详情

    @pytest.mark.asyncio
    async def test_case_insensitive(self, tool):
        """测试大小写不敏感搜索。"""
        result = await tool.execute(pattern="DEF", case_sensitive="false")
        assert result.ok is True
        assert result.data["total_matches"] == 2

    @pytest.mark.asyncio
    async def test_case_sensitive(self, tool):
        """测试大小写敏感搜索。"""
        result = await tool.execute(pattern="DEF", case_sensitive="true")
        assert result.ok is True
        assert result.data["total_matches"] == 0

    @pytest.mark.asyncio
    async def test_no_matches(self, tool):
        """测试无匹配。"""
        result = await tool.execute(pattern="nonexistent")
        assert result.ok is True
        assert result.data["total_matches"] == 0
        assert result.data["files"] == 0

    @pytest.mark.asyncio
    async def test_invalid_regex(self, tool):
        """测试无效正则表达式。"""
        result = await tool.execute(pattern="[invalid(")
        assert result.ok is False
        assert "invalid regex" in result.error.lower()

    @pytest.mark.asyncio
    async def test_empty_pattern(self, tool):
        """测试空模式。"""
        result = await tool.execute(pattern="")
        assert result.ok is False
        assert "required" in result.error.lower()

    @pytest.mark.asyncio
    async def test_context_lines(self, tool, tmp_path):
        """测试上下文行。"""
        # 创建一个更长的测试文件
        test_file = tmp_path / "long_test.py"
        test_file.write_text("line1\nline2\nfunc_target\nline4\nline5\n")

        result = await tool.execute(
            path="long_test.py",
            pattern="func_target",
            context_lines="2",
            output_mode="content"
        )
        assert result.ok is True
        match_data = result.data["matches"][0]
        assert "matches" in match_data
        match = match_data["matches"][0]
        assert "context_before" in match
        assert "context_after" in match
        # 第 3 行，前面有 2 行，后面有 2 行
        assert len(match["context_before"]) == 2
        assert len(match["context_after"]) == 2

    @pytest.mark.asyncio
    async def test_search_directory(self, tool, tmp_path):
        """测试目录搜索。"""
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (subdir / "another.py").write_text("def func3():\n    pass\n")

        result = await tool.execute(pattern="def func", path=".")
        assert result.ok is True
        # 应该找到 2 个文件：test.py (2 个函数) + subdir/another.py (1 个函数)
        assert result.data["files"] == 2
        assert result.data["total_matches"] == 3

    @pytest.mark.asyncio
    async def test_path_escaping(self, tool, tmp_path):
        """测试路径遍历防护。"""
        result = await tool.execute(
            pattern="root",
            path="../../../../etc"
        )
        # 应该被拒绝
        assert result.ok is False or result.data.get("files", 1) == 0
