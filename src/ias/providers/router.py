"""ProviderRouter —— Agent 唯一的 LLM 入口。

按 fallback_chain 顺序尝试：主 Provider 失败（超时/限流/不可用）则降级到下一个，
最终兜底 MockProvider，保证流程不中断。统计调用次数、Token、错误。
"""

from __future__ import annotations

import asyncio
import logging
import os
from collections.abc import AsyncIterator
from typing import Any

import httpx

from ias.core.config import ConfigCenter
from ias.core.exceptions import ProviderError, ProviderUnavailable
from ias.providers.base import LLMProvider
from ias.providers.messages import ChatMessage, LLMResponse
from ias.providers.mock import MockProvider
from ias.providers.ollama import OllamaProvider
from ias.providers.openai_provider import OpenAIProvider
from ias.providers.qwen import QwenProvider
from ias.providers.stepfun import StepFunProvider

logger = logging.getLogger(__name__)


class UsageStats:
    def __init__(self) -> None:
        self.calls: dict[str, int] = {}
        self.tokens: dict[str, int] = {}
        self.errors: dict[str, int] = {}

    def record_call(self, name: str, usage: Any) -> None:
        self.calls[name] = self.calls.get(name, 0) + 1
        self.tokens[name] = self.tokens.get(name, 0) + getattr(usage, "total_tokens", 0)

    def record_error(self, name: str) -> None:
        self.errors[name] = self.errors.get(name, 0) + 1

    def summary(self) -> dict[str, dict[str, int]]:
        return {
            "calls": dict(self.calls),
            "tokens": dict(self.tokens),
            "errors": dict(self.errors),
        }


_PROVIDER_FACTORIES = {
    "stepfun": lambda c: StepFunProvider(
        api_key_env=c.get("api_key_env", "STEPFUN_API_KEY"),
        base_url=c.get("base_url", "https://api.stepfun.com/step_plan"),
        model=c.get("model", "step-3.5-flash-2603"),
        timeout=float(c.get("timeout", 60.0)),
    ),
    "qwen": lambda c: QwenProvider(
        api_key_env=c.get("api_key_env", "DASHSCOPE_API_KEY"),
        base_url=c.get("base_url", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
        model=c.get("model", "qwen-plus"),
    ),
    "openai": lambda c: OpenAIProvider(
        api_key_env=c.get("api_key_env", "OPENAI_API_KEY"),
        base_url=c.get("base_url", "https://api.openai.com/v1"),
        model=c.get("model", "gpt-4o-mini"),
    ),
    "ollama": lambda c: OllamaProvider(
        base_url=c.get("base_url", "http://localhost:11434"),
        model=c.get("model", "qwen2.5:7b"),
    ),
}


def build_provider_chain(prov_cfg: dict[str, Any], offline: bool = False) -> list[LLMProvider]:
    if offline:
        return [MockProvider()]
    chain_names = prov_cfg.get("fallback_chain", ["mock"])
    providers_cfg = prov_cfg.get("providers", {})
    chain: list[LLMProvider] = []
    for name in chain_names:
        if name == "mock":
            continue
        pcfg = providers_cfg.get(name, {})
        factory = _PROVIDER_FACTORIES.get(name)
        if factory:
            chain.append(factory(pcfg))
    chain.append(MockProvider())
    return chain


class ProviderRouter:
    def __init__(
        self,
        chain: list[LLMProvider],
        timeout: float = 60.0,
        offline: bool = False,
    ) -> None:
        self._chain = chain
        self._timeout = timeout
        self._offline = offline
        self._stats = UsageStats()
        self._tripped: set[str] = set()

    @classmethod
    def from_config(cls, config: ConfigCenter) -> ProviderRouter:
        prov_cfg = config.get_section("provider")
        offline = bool(config.get("app.offline", False)) or os.environ.get("IAS_OFFLINE") == "1"
        chain = build_provider_chain(prov_cfg, offline=offline)
        timeout = float(prov_cfg.get("timeout_seconds", 60))
        return cls(chain, timeout=timeout, offline=offline)

    def _candidates(self) -> list[LLMProvider]:
        if self._offline:
            mocks = [p for p in self._chain if p.name == "mock"]
            return mocks or [self._chain[-1]]
        return [p for p in self._chain if p.name not in self._tripped]

    async def chat(
        self,
        messages: list[ChatMessage],
        **kwargs: Any,
    ) -> LLMResponse:
        last_error: Exception | None = None
        for provider in self._candidates():
            try:
                resp = await asyncio.wait_for(
                    provider.chat(messages, **kwargs), timeout=self._timeout
                )
                self._stats.record_call(provider.name, resp.usage)
                return resp
            except ProviderUnavailable as e:
                last_error = e
                self._stats.record_error(provider.name)
                logger.debug("Provider %s unavailable: %s", provider.name, e)
                continue
            except (asyncio.TimeoutError, httpx.HTTPError, Exception) as e:
                last_error = e
                self._tripped.add(provider.name)
                self._stats.record_error(provider.name)
                logger.warning("Provider %s failed: %s, tripping", provider.name, e)
                continue

        mock = next((p for p in self._chain if p.name == "mock"), None)
        if mock:
            logger.error("All providers failed, using mock fallback")
            return await mock.chat(messages, **kwargs)
        raise ProviderError(f"No provider available: {last_error}")

    async def stream(
        self,
        messages: list[ChatMessage],
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        for provider in self._candidates():
            try:
                async for chunk in provider.stream(messages, **kwargs):
                    yield chunk
                return
            except Exception as e:
                self._tripped.add(provider.name)
                self._stats.record_error(provider.name)
                logger.warning("Stream provider %s failed: %s", provider.name, e)
                continue
        mock = next((p for p in self._chain if p.name == "mock"), None)
        if mock:
            async for chunk in mock.stream(messages, **kwargs):
                yield chunk

    @property
    def stats(self) -> UsageStats:
        return self._stats

    @property
    def offline(self) -> bool:
        return self._offline

    def reset_circuit(self) -> None:
        self._tripped.clear()
