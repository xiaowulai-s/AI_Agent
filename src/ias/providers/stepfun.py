"""StepFun (阶跃星辰) Provider（OpenAI 兼容协议）。"""

from __future__ import annotations

import httpx
from typing import Any

from ias.core.exceptions import ProviderUnavailable
from ias.providers._openai_compat import OpenAICompatibleProvider
from ias.providers.messages import ChatMessage, LLMResponse, TokenUsage


class StepFunProvider(OpenAICompatibleProvider):
    def __init__(
        self,
        api_key_env: str = "STEPFUN_API_KEY",
        base_url: str = "https://api.stepfun.com/step_plan",
        model: str = "step-3.5-flash-2603",
        timeout: float = 60.0,
    ) -> None:
        super().__init__("stepfun", base_url, model, api_key_env, timeout)

    def _build_chat_url(self) -> str:
        """构建 chat completions URL。"""
        base = self.base_url.rstrip("/")
        if not base.endswith("/v1"):
            return f"{base}/v1/chat/completions"
        return f"{base}/chat/completions"

    def _payload(
        self,
        messages: list[ChatMessage],
        model: str | None,
        temperature: float,
        response_format: str,
    ) -> dict[str, Any]:
        """StepFun 不支持 response_format 参数，移除该参数。"""
        payload: dict[str, Any] = {
            "model": model or self.default_model,
            "messages": [{"role": m.role.value, "content": m.content} for m in messages],
            "temperature": temperature,
        }
        # StepFun 不支持 response_format 参数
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
        url = self._build_chat_url()

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                resp = await client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
            except httpx.HTTPStatusError as e:
                raise ProviderError(f"StepFun API HTTP error {e.response.status_code}: {e.response.text}") from e
            except httpx.RequestError as e:
                raise ProviderError(f"StepFun API request failed: {e}") from e

        try:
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
        except (KeyError, IndexError) as e:
            raise ProviderError(f"StepFun API response format error: {e}") from e
