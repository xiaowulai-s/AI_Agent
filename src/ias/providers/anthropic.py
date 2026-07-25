"""Anthropic Claude Provider。

支持 Claude 3.5 Sonnet、Claude 3 Opus 等模型。

使用方式：
    from ias.providers.anthropic import AnthropicProvider

    provider = AnthropicProvider()
    response = await provider.chat(messages)
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any

import httpx

from ias.core.exceptions import ProviderUnavailable
from ias.providers.base import LLMProvider
from ias.providers.messages import ChatMessage, LLMResponse, TokenUsage

logger = logging.getLogger(__name__)

# Anthropic API 配置
ANTHROPIC_API_URL = "https://api.anthropic.com/v1"
DEFAULT_MODEL = "claude-3-5-sonnet-20241022"


class AnthropicProvider(LLMProvider):
    """Anthropic Claude Provider。

    支持 Claude 3.5 Sonnet、Claude 3 Opus 等模型。

    使用方式：
        provider = AnthropicProvider()
        response = await provider.chat(messages)
    """

    def __init__(
        self,
        api_key_env: str = "ANTHROPIC_API_KEY",
        base_url: str = ANTHROPIC_API_URL,
        model: str = DEFAULT_MODEL,
        timeout: float = 60.0,
    ) -> None:
        """初始化 Anthropic Provider。

        Args:
            api_key_env: API Key 环境变量名
            base_url: API 基础 URL
            model: 默认模型
            timeout: 超时时间（秒）
        """
        self.name = "anthropic"
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.default_model = model
        self._api_key_env = api_key_env
        self._api_key = os.environ.get(api_key_env, "")
        self._timeout = timeout
        logger.info(f"AnthropicProvider 初始化 (model={model})")

    def is_configured(self) -> bool:
        """检查是否已配置。

        Returns:
            是否配置了 API Key
        """
        return bool(self._api_key)

    def _ensure_key(self) -> str:
        """确保 API Key 已配置。

        Returns:
            API Key

        Raises:
            ProviderUnavailable: 如果未配置 API Key
        """
        if not self._api_key:
            raise ProviderUnavailable(
                f"Anthropic 未配置 API Key（环境变量 {self._api_key_env}）"
            )
        return self._api_key

    def _headers(self) -> dict[str, str]:
        """构建请求头。

        Returns:
            请求头字典
        """
        return {
            "x-api-key": self._ensure_key(),
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

    def _convert_messages(
        self, messages: list[ChatMessage]
    ) -> tuple[str, list[dict[str, Any]]]:
        """转换消息格式。

        Anthropic 的 API 需要分离 system message 和 user/assistant messages。

        Args:
            messages: 消息列表

        Returns:
            (system_prompt, messages_list)
        """
        system_prompt = ""
        converted_messages = []

        for msg in messages:
            if msg.role.value == "system":
                system_prompt += msg.content + "\n"
            else:
                converted_messages.append(
                    {
                        "role": msg.role.value,
                        "content": msg.content,
                    }
                )

        return system_prompt.strip(), converted_messages

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        max_tokens: int = 4096,
        **kwargs: Any,
    ) -> LLMResponse:
        """发送聊天请求。

        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大 token 数
            **kwargs: 其他参数

        Returns:
            LLM 响应

        Raises:
            ProviderUnavailable: 如果未配置 API Key
            httpx.HTTPStatusError: 如果请求失败
        """
        system_prompt, converted_messages = self._convert_messages(messages)

        payload: dict[str, Any] = {
            "model": model or self.model,
            "messages": converted_messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        if system_prompt:
            payload["system"] = system_prompt

        headers = self._headers()
        url = f"{self.base_url}/messages"

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                resp = await client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
            except httpx.HTTPStatusError as e:
                logger.error(f"Anthropic API HTTP error {e.response.status_code}: {e.response.text}")
                raise ProviderUnavailable(
                    f"Anthropic API 错误 {e.response.status_code}: {e.response.text}"
                ) from e
            except httpx.RequestError as e:
                logger.error(f"Anthropic API 请求失败: {e}")
                raise ProviderUnavailable(f"Anthropic API 请求失败: {e}") from e

        try:
            # 解析响应
            content = data["content"][0]["text"]
            usage = data.get("usage", {})

            return LLMResponse(
                content=content,
                usage=TokenUsage(
                    prompt_tokens=usage.get("input_tokens", 0),
                    completion_tokens=usage.get("output_tokens", 0),
                    total_tokens=usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
                ),
                model=data.get("model", self.model),
                finish_reason=data.get("stop_reason", "stop"),
                raw=data,
            )
        except (KeyError, IndexError) as e:
            logger.error(f"Anthropic API 响应格式错误: {e}")
            raise ProviderUnavailable(f"Anthropic API 响应格式错误: {e}") from e

    async def stream(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        max_tokens: int = 4096,
        **kwargs: Any,
    ):
        """流式聊天。

        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大 token 数
            **kwargs: 其他参数

        Yields:
            文本片段
        """
        system_prompt, converted_messages = self._convert_messages(messages)

        payload: dict[str, Any] = {
            "model": model or self.model,
            "messages": converted_messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": True,
        }

        if system_prompt:
            payload["system"] = system_prompt

        headers = self._headers()
        url = f"{self.base_url}/messages"

        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream("POST", url, headers=headers, json=payload) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data_str = line[6:]
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                        if chunk.get("type") == "content_block_delta":
                            delta = chunk.get("delta", {})
                            text = delta.get("text", "")
                            if text:
                                yield text
                    except json.JSONDecodeError:
                        continue

    def get_supported_models(self) -> list[str]:
        """获取支持的模型列表。

        Returns:
            支持的模型列表
        """
        return [
            "claude-3-5-sonnet-20241022",
            "claude-3-5-haiku-20241022",
            "claude-3-opus-20240229",
            "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307",
        ]

    def get_model_info(self, model: str | None = None) -> dict[str, Any]:
        """获取模型信息。

        Args:
            model: 模型名称，None 表示默认模型

        Returns:
            模型信息
        """
        model_name = model or self.model

        model_info = {
            "claude-3-5-sonnet-20241022": {
                "name": "Claude 3.5 Sonnet",
                "context_window": 200000,
                "max_output": 8192,
                "supports_vision": True,
            },
            "claude-3-opus-20240229": {
                "name": "Claude 3 Opus",
                "context_window": 200000,
                "max_output": 4096,
                "supports_vision": True,
            },
            "claude-3-haiku-20240307": {
                "name": "Claude 3 Haiku",
                "context_window": 200000,
                "max_output": 4096,
                "supports_vision": True,
            },
        }

        return model_info.get(
            model_name,
            {
                "name": model_name,
                "context_window": 200000,
                "max_output": 4096,
                "supports_vision": False,
            },
        )
