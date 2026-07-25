"""ProtocolSpec / FieldSpec —— 协议规格数据模型。"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class FieldSpec(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str
    offset: int = 0
    length: int = 1
    type: str = "uint8"
    byte_order: str = "big"
    description: str | None = None


class ProtocolSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    version: str = "1.0"
    transport: str = "tcp"
    description: str = ""
    frame_format: str = ""
    fields: list[FieldSpec] = Field(default_factory=list)
    crc_config: dict[str, Any] = Field(default_factory=dict)
