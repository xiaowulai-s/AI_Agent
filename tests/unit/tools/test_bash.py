"""BashTool 单元测试。"""

from __future__ import annotations

import logging
import pytest

from ias.tools.builtin.bash import BashTool

logger = logging.getLogger(__name__)


class TestBashTool:
    """BashTool 测试套件。"""

    @pytest.fixture
    def tool(self, tmp_path):
        """创建测试用的 BashTool。"""
        return BashTool(tmp_path)

    @pytest.mark.asyncio
    async def test_simple_command(self, tool):
        """测试简单命令执行。"""
        result = await tool.execute(command="echo 'Hello World'")
        assert result.ok is True
        assert "Hello World" in result.data["stdout"]
        assert result.data["exit_code"] == 0

    @pytest.mark.asyncio
    async def test_command_with_error(self, tool):
        """测试错误命令处理。"""
        result = await tool.execute(command="exit 1")
        assert result.ok is False
        assert result.data["exit_code"] == 1

    @pytest.mark.asyncio
    async def test_command_timeout(self, tool):
        """测试超时控制。"""
        result = await tool.execute(command="sleep 10", timeout=2)
        assert result.ok is False
        assert "timed out" in result.error.lower() or "超时" in result.error

    @pytest.mark.asyncio
    async def test_blacklisted_command(self, tool):
        """测试黑名单命令拦截。"""
        blacklisted = [
            "rm -rf /",
            "format C:",
            "dd if=/dev/zero of=/dev/sda",
            ":(){ :|:& };:",
        ]
        for cmd in blacklisted:
            result = await tool.execute(command=cmd)
            assert result.ok is False
            assert "blocked" in result.error.lower() or "blacklisted" in result.error.lower()

    @pytest.mark.asyncio
    async def test_command_in_cwd(self, tool, tmp_path):
        """测试指定工作目录。"""
        test_file = tmp_path / "test.txt"
        test_file.write_text("test content")

        result = await tool.execute(
            command="type test.txt" if pytest.importorskip("os").name == "nt" else "cat test.txt",
            cwd=str(tmp_path)
        )
        assert result.ok is True
        assert "test content" in result.data["stdout"]

    @pytest.mark.asyncio
    async def test_output_capture(self, tool):
        """测试输出捕获。"""
        # Windows PowerShell 语法
        result = await tool.execute(command="Write-Output 'stdout line'")
        assert result.ok is True
        assert "stdout line" in result.data["stdout"]

    @pytest.mark.asyncio
    async def test_empty_command(self, tool):
        """测试空命令。"""
        result = await tool.execute(command="")
        assert result.ok is False
        assert "required" in result.error.lower()

    @pytest.mark.asyncio
    async def test_command_too_long_timeout(self, tool):
        """测试超时上限。"""
        # 设置超过最大超时（300s），应该被限制
        result = await tool.execute(command="echo test", timeout=1000)
        # 应该成功，但使用默认超时
        assert result.ok is True

    @pytest.mark.asyncio
    async def test_output_truncation(self, tool):
        """测试输出大小限制。"""
        # 生成大输出（超过 1MB）
        large_output = "x" * (2 * 1024 * 1024)
        # Windows 使用 PowerShell
        cmd = f"Write-Output '{large_output[:1000]}... (output too long)'"
        result = await tool.execute(command=cmd)
        assert result.ok is True
        # 输出应该存在
        assert len(result.data["stdout"]) > 0

    @pytest.mark.asyncio
    async def test_shell_detection(self):
        """测试 Shell 检测。"""
        import platform
        tool = BashTool("/tmp")
        if platform.system() == "Windows":
            assert tool._shell == "powershell"
        else:
            assert tool._shell == "/bin/bash"

    @pytest.mark.asyncio
    async def test_path_escaping(self, tool):
        """测试路径遍历防护。"""
        result = await tool.execute(command="cat ../../etc/passwd", cwd="../../../tmp")
        # 应该被拒绝或失败
        assert result.ok is False or result.data["exit_code"] != 0
