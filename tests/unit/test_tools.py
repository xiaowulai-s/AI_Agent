"""Tool Manager 单元测试。"""

from __future__ import annotations

from pathlib import Path

import pytest

from ias.tools.builtin.filesystem import FilesystemTool
from ias.tools.manager import ToolManager


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    ws = tmp_path / "workspace"
    ws.mkdir()
    return ws


@pytest.fixture
def fs_tool(workspace: Path) -> FilesystemTool:
    return FilesystemTool(workspace)


@pytest.fixture
def manager(workspace: Path) -> ToolManager:
    mgr = ToolManager()
    mgr.register(FilesystemTool(workspace))
    return mgr


# ---- FilesystemTool ----


async def test_filesystem_write_then_read(fs_tool: FilesystemTool):
    r = await fs_tool.execute(action="write", path="src/main.py", content="print('hi')")
    assert r.ok
    r2 = await fs_tool.execute(action="read", path="src/main.py")
    assert r2.ok and r2.data == "print('hi')"


async def test_filesystem_path_escape_rejected(fs_tool: FilesystemTool):
    r = await fs_tool.execute(action="read", path="../../etc/passwd")
    assert not r.ok and "escapes workspace" in r.error


async def test_filesystem_mkdir_and_list(fs_tool: FilesystemTool):
    r = await fs_tool.execute(action="mkdir", path="config")
    assert r.ok
    await fs_tool.execute(action="write", path="config/app.yaml", content="name: test")
    r2 = await fs_tool.execute(action="list", path="config")
    assert r2.ok
    # 新格式：data 是字典列表
    assert any(entry.get("name") == "app.yaml" for entry in r2.data)


async def test_filesystem_exists(fs_tool: FilesystemTool):
    r = await fs_tool.execute(action="exists", path="nope.txt")
    assert r.ok and r.data is False
    await fs_tool.execute(action="write", path="real.txt", content="x")
    r2 = await fs_tool.execute(action="exists", path="real.txt")
    assert r2.data is True


# ---- ToolManager 鉴权 ----


async def test_toolmanager_authorize_allowed(manager: ToolManager):
    mgr = ToolManager(permissions={"generator": {"filesystem"}})
    mgr.register(FilesystemTool(Path(".")))
    assert mgr.authorize("filesystem", "generator") is True


async def test_toolmanager_authorize_forbidden(manager: ToolManager):
    mgr = ToolManager(permissions={"architect": set()})
    assert mgr.authorize("filesystem", "architect") is False


async def test_toolmanager_default_allow(manager: ToolManager):
    assert manager.authorize("filesystem", "unknown_agent") is True


async def test_toolmanager_invoke_not_found(manager: ToolManager):
    r = await manager.invoke("nonexistent", {}, caller="test")
    assert not r.ok and "not found" in r.error
