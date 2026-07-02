"""ArchitectAgent / GeneratorAgent 单元测试。"""

from __future__ import annotations

from pathlib import Path

import pytest

from ias.agents.builtin.architect_agent import ArchitectAgent
from ias.agents.builtin.generator_agent import GeneratorAgent
from ias.agents.context import AgentDeps
from ias.knowledge import KnowledgeBundle
from ias.knowledge.project_center.center import ProjectTemplateCenter
from ias.knowledge.protocol_center.center import ProtocolCenter
from ias.memory.store import MemoryStore
from ias.planner.task import Task
from ias.prompts.manager import PromptManager
from ias.providers.mock import DEFAULT_ARCHITECT_VARS, MockProvider
from ias.providers.router import ProviderRouter
from ias.tools.manager import ToolManager

_TEMPLATES = (
    Path(__file__).resolve().parents[2]
    / "src" / "ias" / "knowledge" / "project_center" / "templates"
)
_SPECS = (
    Path(__file__).resolve().parents[2]
    / "src" / "ias" / "knowledge" / "protocol_center" / "specs"
)
_PROMPTS = (
    Path(__file__).resolve().parents[2]
    / "src" / "ias" / "prompts" / "templates"
)


@pytest.fixture
def ctx() -> AgentDeps:
    router = ProviderRouter(chain=[MockProvider()], offline=True)
    knowledge = KnowledgeBundle(
        templates=ProjectTemplateCenter(_TEMPLATES),
        protocols=ProtocolCenter(_SPECS),
    )
    return AgentDeps(
        provider=router,
        memory=MemoryStore(),
        tools=ToolManager(),
        prompts=PromptManager(_PROMPTS),
        knowledge=knowledge,
    )


async def test_architect_returns_variables(ctx: AgentDeps):
    agent = ArchitectAgent(ctx)
    task = Task(id="a1", title="架构分析", agent="architect",
                params={"requirement": "开发一个支持 Modbus TCP 的 SF6 监测软件"})
    result = await agent.run(task)
    assert result.ok
    assert "project_name" in result.data
    assert "template" in result.data


async def test_architect_offline_uses_mock(ctx: AgentDeps):
    agent = ArchitectAgent(ctx)
    task = Task(id="a1", title="架构分析", agent="architect",
                params={"requirement": "test requirement"})
    result = await agent.run(task)
    assert result.ok
    assert result.data["project_name"] == DEFAULT_ARCHITECT_VARS["project_name"]


async def test_generator_writes_files(ctx: AgentDeps, tmp_path):
    agent = GeneratorAgent(ctx)
    variables = dict(DEFAULT_ARCHITECT_VARS)
    variables["app_title"] = "SF6 Monitor"
    variables["author"] = "IAS"
    task = Task(id="g1", title="项目生成", agent="generator",
                params={"variables": variables, "workspace": str(tmp_path)})
    result = await agent.run(task)
    assert result.ok
    assert len(result.artifacts) > 0
    assert any("main.py" in a for a in result.artifacts)


async def test_generator_with_real_template(ctx: AgentDeps, tmp_path):
    agent = GeneratorAgent(ctx)
    variables = {
        "project_name": "my_project",
        "template": "pyside6_basic",
        "app_title": "Test App",
        "author": "Tester",
        "use_modbus": True,
    }
    task = Task(id="g1", title="项目生成", agent="generator",
                params={"variables": variables, "workspace": str(tmp_path)})
    result = await agent.run(task)
    assert result.ok
    main_py = (tmp_path / "main.py").read_text(encoding="utf-8")
    assert "Test App" in main_py
    assert (tmp_path / "protocol" / "parser.py").exists()
