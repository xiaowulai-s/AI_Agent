"""Provider 抽象层单元测试（Mock + Registry）。"""

from __future__ import annotations

import json

import pytest

from ias.core.exceptions import ProviderError
from ias.providers.messages import ChatMessage, Role
from ias.providers.mock import DEFAULT_TASK_TREE, MockProvider
from ias.providers.registry import ProviderRegistry


@pytest.mark.asyncio
async def test_mock_chat_returns_json():
    p = MockProvider()
    msgs = [ChatMessage(role=Role.USER, content="开发一个支持 Modbus TCP 的 SF6 监测软件")]
    resp = await p.chat(msgs, response_format="json")
    data = json.loads(resp.content)
    assert "tasks" in data
    assert len(data["tasks"]) == 4


@pytest.mark.asyncio
async def test_mock_chat_text_mode():
    p = MockProvider()
    msgs = [ChatMessage(role=Role.USER, content="hello world")]
    resp = await p.chat(msgs, response_format="text")
    assert "hello world" in resp.content


@pytest.mark.asyncio
async def test_mock_token_usage_consistent():
    p = MockProvider()
    msgs = [ChatMessage(role=Role.USER, content="some input text for token counting")]
    resp = await p.chat(msgs, response_format="json")
    assert resp.usage.prompt_tokens > 0
    assert resp.usage.completion_tokens > 0
    assert resp.usage.total_tokens == resp.usage.prompt_tokens + resp.usage.completion_tokens


@pytest.mark.asyncio
async def test_mock_stream_yields_chunks():
    p = MockProvider()
    msgs = [ChatMessage(role=Role.USER, content="stream test")]
    chunks = [c async for c in p.stream(msgs)]
    assert len(chunks) > 0
    assert "".join(chunks).strip() != ""


@pytest.mark.asyncio
async def test_mock_embed_dimension():
    p = MockProvider()
    vecs = await p.embed(["a", "b"])
    assert len(vecs) == 2
    assert all(len(v) == 8 for v in vecs)


@pytest.mark.asyncio
async def test_mock_custom_json_response():
    custom = {"result": "ok", "items": [1, 2, 3]}
    p = MockProvider(json_response=custom)
    resp = await p.chat([], response_format="json")
    assert json.loads(resp.content) == custom


def test_registry_register_and_get():
    reg = ProviderRegistry()
    mock = MockProvider()
    reg.register(mock)
    assert reg.has("mock")
    assert reg.get("mock") is mock
    assert "mock" in reg.list()


def test_registry_missing_raises():
    reg = ProviderRegistry()
    with pytest.raises(ProviderError):
        reg.get("nonexistent")


def test_default_task_tree_shape():
    assert "tasks" in DEFAULT_TASK_TREE
    for t in DEFAULT_TASK_TREE["tasks"]:
        assert {"id", "title", "agent", "dependencies"} <= set(t.keys())


@pytest.mark.asyncio
async def test_mock_architect_prompt_aware():
    """包含'项目变量'的消息应返回架构变量 JSON 而非任务树。"""
    from ias.providers.mock import DEFAULT_ARCHITECT_VARS

    p = MockProvider()
    msgs = [ChatMessage(role=Role.USER, content="你是工业软件架构师。分析需求并输出项目变量")]
    resp = await p.chat(msgs, response_format="json")
    data = json.loads(resp.content)
    assert "project_name" in data
    assert data["project_name"] == DEFAULT_ARCHITECT_VARS["project_name"]
    assert "tasks" not in data


@pytest.mark.asyncio
async def test_mock_planner_prompt_aware():
    """包含'任务树'的消息应返回任务树 JSON。"""
    p = MockProvider()
    msgs = [ChatMessage(role=Role.USER, content="你是工业软件架构师。请把需求拆解为任务树")]
    resp = await p.chat(msgs, response_format="json")
    data = json.loads(resp.content)
    assert "tasks" in data
    assert len(data["tasks"]) == 4
