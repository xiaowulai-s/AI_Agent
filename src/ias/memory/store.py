"""MemoryStore —— 四层记忆聚合门面。

short 必有；project / long / vector 按需注入。
组合根（runtime.py）负责装配具体后端并传入。
"""

from __future__ import annotations

from typing import Any

from ias.memory.long_term import LongTermMemory
from ias.memory.project import ProjectMemory
from ias.memory.short_term import ShortTermMemory


class MemoryStore:
    def __init__(
        self,
        short: ShortTermMemory | None = None,
        project: ProjectMemory | None = None,
        long_term: LongTermMemory | None = None,
        vector: Any | None = None,
    ) -> None:
        self.short = short if short is not None else ShortTermMemory()
        self.project = project
        self.long = long_term
        self.vector = vector
