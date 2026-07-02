"""OpenAI 兼容协议共享实现（DeepSeek / Qwen / OpenAI 共用）。

未配置 API Key 时 chat/stream 抛 ProviderUnavailable，由 ProviderRouter 触发降级。
"""

from __future__ import annotations

import json
import logging
import os
from collections.abc import AsyncIterator
from typing import Any

import httpx

from ias.core.exceptions import ProviderUnavailable
from ias.providers.base import LLMProvider
from ias.providers.messages import ChatMessage, LLMResponse, TokenUsage

logger = logging.getLogger(__name__)


class OpenAICompatibleProvider(LLMProvider):
    def __init__(
        self,
        name: str,
        base_url: str,
        model: str,
        api_key_env: str = "",
        timeout: float = 60.0,
    ) -> None:
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.default_model = model
        self._api_key_env = api_key_env
        self._api_key = os.environ.get(api_key_env, "") if api_key_env else ""
        self._timeout = timeout

    def is_configured(self) -> bool:
        return bool(self._api_key)

    def _ensure_key(self) -> str:
        if not self._api_key:
            raise ProviderUnavailable(
                f"{self.name} 未配置 API Key（环境变量 {self._api_key_env}）"
            )
        return self._api_key

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._ensure_key()}",
            "Content-Type": "application/json",
        }

    def _payload(
        self,
        messages: list[ChatMessage],
        model: str | None,
        temperature: float,
        response_format: str,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": model or self.default_model,
            "messages": [{"role": m.role.value, "content": m.content} for m in messages],
            "temperature": temperature,
        }
        if response_format == "json":
            payload["response_format"] = {"type": "json_object"}
        return payload

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        response_format: str = "text",
        **kwargs: Any,
    ) -> LLMResponse:
        headers = self._headers()
        payload = self._payload(messages, model, temperature, response_format)
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions", headers=headers, json=payload
            )
            resp.raise_for_status()
            data = resp.json()

        choice = data["choices"][0]
        usage = data.get("usage", {})
        return LLMResponse(
            content=choice["message"]["content"],
            usage=TokenUsage(
                prompt_tokens=usage.get("prompt_tokens", 0),
                completion_tokens=usage.get("completion_tokens", 0),
                total_tokens=usage.get("total_tokens", 0),
            ),
            model=data.get("model", self.default_model),
            finish_reason=choice.get("finish_reason", "stop"),
            raw=data,
        )

    async def stream(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        headers = self._headers()
        payload = self._payload(messages, model, temperature, "text")
        payload["stream"] = True
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream(
                "POST", f"{self.base_url}/chat/completions", headers=headers, json=payload
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    chunk = json.loads(data)
                    delta = chunk["choices"][0].get("delta", {}).get("content", "")
                    if delta:
                        yield delta

    async def embed(self, texts: list[str]) -> list[list[float]]:
        headers = self._headers()
        payload = {"model": "text-embedding-3-small", "input": texts}
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(
                f"{self.base_url}/embeddings", headers=headers, json=payload
            )
            resp.raise_for_status()
            data = resp.json()
        return [d["embedding"] for d in data["data"]]
