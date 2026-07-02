"""记忆层抽象接口。"""

from __future__ import annotations

from typing import Any, Protocol


class PersistentMemory(Protocol):
    """持久记忆接口（long_term / project 共用，SQLite 后端）。"""

    def save(self, namespace: str, key: str, value: dict[str, Any]) -> None: ...

    def load(self, namespace: str, key: str) -> dict[str, Any] | None: ...

    def list_keys(self, namespace: str) -> list[str]: ...


class VectorMemoryProtocol(Protocol):
    """向量记忆接口（Phase2 用 Chroma 实现）。"""

    def add(self, docs: list[str], metas: list[dict[str, Any]]) -> None: ...

    def query(self, text: str, top_k: int = 5) -> list[Any]: ...
