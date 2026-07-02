"""LLMProvider 抽象基类。

所有具体 Provider（DeepSeek/Qwen/OpenAI/Ollama/Mock）实现此接口。
Agent 不直接持有 Provider，统一经 ProviderRouter 调用。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import Any, Literal

from ias.providers.messages import ChatMessage, LLMResponse


class LLMProvider(ABC):
    name: str = ""
    default_model: str = ""

    @abstractmethod
    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        response_format: Literal["text", "json"] = "text",
        **kwargs: Any,
    ) -> LLMResponse:
        """同步对话，返回完整响应。"""

    @abstractmethod
    async def stream(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """流式对话，逐 token 返回。"""

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """文本向量化。默认不支持，子类按需覆盖。"""
        raise NotImplementedError(f"{self.name} 不支持 embed")
