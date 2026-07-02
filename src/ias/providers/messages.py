"""LLM 消息与响应的数据模型。"""

from __future__ import annotations

from decimal import Decimal
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Role(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class ChatMessage(BaseModel):
    role: Role
    content: str
    name: str | None = None
    tool_call_id: str | None = None


class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    price_per_1k_input: Decimal = Decimal("0")
    price_per_1k_output: Decimal = Decimal("0")

    @property
    def cost(self) -> Decimal:
        return (
            Decimal(self.prompt_tokens) * self.price_per_1k_input
            + Decimal(self.completion_tokens) * self.price_per_1k_output
        ) / Decimal("1000")


class LLMResponse(BaseModel):
    content: str
    usage: TokenUsage = Field(default_factory=TokenUsage)
    model: str = ""
    finish_reason: str = "stop"
    raw: Any = None
