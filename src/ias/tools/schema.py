"""工具参数 JSON Schema 构建辅助（供 LLM function-calling）。"""

from __future__ import annotations

from typing import Any


def object_schema(
    properties: dict[str, dict[str, Any]],
    required: list[str] | None = None,
    description: str = "",
) -> dict[str, Any]:
    schema: dict[str, Any] = {"type": "object", "properties": properties}
    if required:
        schema["required"] = required
    if description:
        schema["description"] = description
    return schema


def string_schema(description: str = "", enum: list[str] | None = None) -> dict[str, Any]:
    s: dict[str, Any] = {"type": "string", "description": description}
    if enum:
        s["enum"] = enum
    return s
