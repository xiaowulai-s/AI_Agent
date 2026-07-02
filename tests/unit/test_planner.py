"""Planner 单元测试。"""

from __future__ import annotations

from pathlib import Path

import pytest

from ias.core.exceptions import PlannerError
from ias.planner.llm_planner import LLMPlanner
from ias.planner.task import TaskStatus, TaskTree
from ias.prompts.manager import PromptManager
from ias.providers.mock import MockProvider
from ias.providers.router import ProviderRouter

TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "src" / "ias" / "prompts" / "templates"


@pytest.fixture
def prompts() -> PromptManager:
    return PromptManager(TEMPLATES_DIR)


@pytest.fixture
def router() -> ProviderRouter:
    return ProviderRouter(chain=[MockProvider()], offline=True)


async def test_planner_produces_valid_task_tree(router: ProviderRouter, prompts: PromptManager):
    planner = LLMPlanner(router, prompts)
    tree = await planner.plan("开发一个支持 Modbus TCP 的 SF6 监测软件")
    assert isinstance(tree, TaskTree)
    assert len(tree.tasks) == 4
    assert tree.tasks[0].id == "t1"
    assert tree.tasks[0].dependencies == []


async def test_planner_dependencies_correct(router: ProviderRouter, prompts: PromptManager):
    planner = LLMPlanner(router, prompts)
    tree = await planner.plan("test")
    t4 = tree.get("t4")
    assert t4 is not None
    assert set(t4.dependencies) == {"t2", "t3"}


async def test_planner_topological_order(router: ProviderRouter, prompts: PromptManager):
    planner = LLMPlanner(router, prompts)
    tree = await planner.plan("test")
    ordered = tree.topological_order()
    assert len(ordered) == 4
    # t1 必须在 t2/t3 之前，t4 必须最后
    ids = [t.id for t in ordered]
    assert ids[0] == "t1"
    assert ids[-1] == "t4"


async def test_planner_invalid_json_raises():
    bad_provider = ProviderRouter(chain=[MockProvider(json_response={"bad": "data"})], offline=True)
    prompts = PromptManager(TEMPLATES_DIR)
    planner = LLMPlanner(bad_provider, prompts)
    with pytest.raises(PlannerError):
        await planner.plan("test")


async def test_task_default_status():
    from ias.planner.task import Task

    t = Task(id="x", title="test", agent="generator")
    assert t.status == TaskStatus.PENDING
    assert t.dependencies == []
