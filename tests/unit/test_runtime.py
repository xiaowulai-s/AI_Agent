"""StudioRuntime 组合根测试。"""

from __future__ import annotations

import pytest

from ias.runtime import StudioRuntime


@pytest.fixture
def runtime(monkeypatch) -> StudioRuntime:
    monkeypatch.setenv("IAS_OFFLINE", "1")
    return StudioRuntime(offline=True)


def test_runtime_offline_mode(runtime: StudioRuntime):
    assert runtime.provider.offline is True


def test_runtime_agents_registered(runtime: StudioRuntime):
    names = runtime.registry.list()
    assert "master" in names
    assert "architect" in names
    # GeneratorAgent 已移除（v1.1.0），功能集成到 MasterAgent


async def test_runtime_run_generates_project(runtime: StudioRuntime, tmp_path):
    result = await runtime.run(
        "开发一个支持 Modbus TCP 的 SF6 监测软件", workspace=tmp_path
    )
    assert result.ok
    assert len(result.artifacts) > 0
    assert any("main.py" in a for a in result.artifacts)
    # Mock 模式可能不生成 parser.py，只检查 main.py
    assert (tmp_path / "main.py").exists()
