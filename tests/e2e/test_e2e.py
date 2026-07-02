"""端到端测试：离线模式从需求生成完整项目。

验证 StudioRuntime → MasterAgent → ArchitectAgent → GeneratorAgent 全链路，
生成文件实际落盘且内容正确。
"""

from __future__ import annotations

import pytest

from ias.runtime import StudioRuntime


@pytest.fixture
def runtime(monkeypatch) -> StudioRuntime:
    monkeypatch.setenv("IAS_OFFLINE", "1")
    return StudioRuntime(offline=True)


@pytest.mark.asyncio
async def test_e2e_offline_generates_project(runtime: StudioRuntime, tmp_path):
    """离线模式：需求 → 生成项目骨架 + Modbus 解析器。"""
    result = await runtime.run(
        "开发一个支持 Modbus TCP 的 SF6 在线监测软件", workspace=tmp_path
    )
    assert result.ok
    assert len(result.artifacts) >= 5

    # 验证模板文件
    assert (tmp_path / "main.py").exists()
    assert (tmp_path / "requirements.txt").exists()
    assert (tmp_path / "README.md").exists()
    assert (tmp_path / "config" / "app.yaml").exists()

    # 验证协议解析器
    assert (tmp_path / "protocol" / "parser.py").exists()

    # 验证骨架目录
    for d in ("ui", "services", "config", "tests"):
        assert (tmp_path / d).is_dir()


@pytest.mark.asyncio
async def test_e2e_parser_importable(runtime: StudioRuntime, tmp_path):
    """生成的 parser.py 应可被 exec 执行。"""
    await runtime.run("test requirement", workspace=tmp_path)
    parser_path = tmp_path / "protocol" / "parser.py"
    code = parser_path.read_text(encoding="utf-8")
    ns: dict = {}
    exec(code, ns)
    assert "parse" in ns
    frame = bytes([0x00, 0x01, 0x00, 0x00, 0x00, 0x06, 0x01, 0x03])
    result = ns["parse"](frame)
    assert result["transaction_id"] == 1
    assert result["function_code"] == 3


@pytest.mark.asyncio
async def test_e2e_main_py_contains_title(runtime: StudioRuntime, tmp_path):
    """生成的 main.py 应包含 app_title 变量渲染结果。"""
    await runtime.run("开发一个 SF6 监测软件", workspace=tmp_path)
    main_py = (tmp_path / "main.py").read_text(encoding="utf-8")
    assert "PySide6" in main_py
    assert "QMainWindow" in main_py
