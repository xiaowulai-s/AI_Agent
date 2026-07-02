"""AgentDeps —— Agent 依赖注入容器。

组合根（runtime.py）负责装配所有依赖并传入，Agent 只声明依赖、不自行 new。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ias.memory.store import MemoryStore
from ias.prompts.manager import PromptManager
from ias.providers.router import ProviderRouter
from ias.tools.manager import ToolManager


@dataclass
class AgentDeps:
    provider: ProviderRouter
    memory: MemoryStore
    tools: ToolManager
    prompts: PromptManager
    knowledge: Any = None
