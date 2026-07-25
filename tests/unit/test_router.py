"""ProviderRouter 降级与统计测试。"""

from __future__ import annotations

import json

import pytest

from ias.core.config import ConfigCenter
from ias.core.utils import project_root
from ias.providers.deepseek import DeepSeekProvider
from ias.providers.messages import ChatMessage, Role
from ias.providers.mock import MockProvider
from ias.providers.router import ProviderRouter, build_provider_chain


@pytest.mark.asyncio
async def test_router_offline_uses_mock(monkeypatch):
    monkeypatch.setenv("IAS_OFFLINE", "1")
    cc = ConfigCenter(project_root() / "config")
    router = ProviderRouter.from_config(cc)
    assert router.offline is True
    msgs = [ChatMessage(role=Role.USER, content="test")]
    resp = await router.chat(msgs, response_format="json")
    assert "tasks" in json.loads(resp.content)


@pytest.mark.asyncio
async def test_router_fallback_when_no_key(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    router = ProviderRouter(chain=[DeepSeekProvider(), MockProvider()], timeout=5)
    msgs = [ChatMessage(role=Role.USER, content="hello")]
    resp = await router.chat(msgs)
    assert resp.model == "mock-1.0"
    assert router.stats.errors.get("deepseek", 0) >= 1


@pytest.mark.asyncio
async def test_router_uses_first_working():
    router = ProviderRouter(chain=[MockProvider()], offline=False)
    msgs = [ChatMessage(role=Role.USER, content="hi")]
    resp = await router.chat(msgs, response_format="json")
    assert "tasks" in json.loads(resp.content)


def test_build_chain_offline():
    chain = build_provider_chain({}, offline=True)
    assert len(chain) == 1
    assert chain[0].name == "mock"


def test_build_chain_with_real_providers():
    cfg = {
        "fallback_chain": ["stepfun", "qwen", "mock"],
        "providers": {
            "stepfun": {
                "base_url": "https://api.stepfun.com/step_plan",
                "model": "step-3.5-flash-2603",
                "api_key_env": "STEPFUN_API_KEY",
            },
            "qwen": {
                "base_url": "https://x",
                "model": "qwen-plus",
                "api_key_env": "DASHSCOPE_API_KEY",
            },
        },
    }
    chain = build_provider_chain(cfg, offline=False)
    names = [p.name for p in chain]
    assert names == ["stepfun", "qwen", "mock"]


def test_deepseek_not_configured_without_key(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    p = DeepSeekProvider()
    assert p.is_configured() is False


@pytest.mark.asyncio
async def test_router_stats_records_calls():
    router = ProviderRouter(chain=[MockProvider()], offline=False)
    msgs = [ChatMessage(role=Role.USER, content="stats test")]
    await router.chat(msgs)
    assert router.stats.calls.get("mock", 0) >= 1


@pytest.mark.asyncio
async def test_router_from_config_offline_env(monkeypatch):
    monkeypatch.setenv("IAS_OFFLINE", "1")
    cc = ConfigCenter(project_root() / "config")
    router = ProviderRouter.from_config(cc)
    assert router.offline is True
