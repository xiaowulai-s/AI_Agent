"""向量记忆：Phase2 用 Chroma 实现。

Phase1 仅占位，store 中 vector 字段为 None。
"""

from __future__ import annotations

from typing import Any


class VectorMemory:
    """占位实现，Phase2 替换为 chromadb 后端。"""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        raise NotImplementedError("向量记忆在 Phase2 实现（chromadb）")

    def add(self, docs: list[str], metas: list[dict[str, Any]]) -> None:
        raise NotImplementedError

    def query(self, text: str, top_k: int = 5) -> list[Any]:
        raise NotImplementedError
