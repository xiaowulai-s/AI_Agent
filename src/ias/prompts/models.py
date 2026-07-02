"""Prompt 模板数据模型。"""

from __future__ import annotations

from pydantic import BaseModel, Field


class PromptTemplate(BaseModel):
    id: str
    version: str = "1.0"
    description: str = ""
    required_vars: list[str] = Field(default_factory=list)
    template: str
