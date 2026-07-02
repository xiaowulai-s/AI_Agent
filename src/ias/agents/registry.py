"""AgentRegistry —— Agent 注册、查找、配置化创建。"""

from __future__ import annotations

import importlib
import logging
from typing import Any

from ias.agents.base import Agent
from ias.agents.context import AgentDeps

logger = logging.getLogger(__name__)


class AgentRegistry:
    def __init__(self) -> None:
        self._agents: dict[str, Agent] = {}

    def register(self, agent: Agent) -> None:
        if not agent.name:
            raise ValueError("Agent must have a name")
        self._agents[agent.name] = agent
        logger.info("Registered agent: %s", agent.name)

    def get(self, name: str) -> Agent | None:
        return self._agents.get(name)

    def require(self, name: str) -> Agent:
        agent = self._agents.get(name)
        if agent is None:
            raise KeyError(f"Agent not found: {name}")
        return agent

    def list(self) -> list[str]:
        return list(self._agents.keys())

    def create_from_config(self, config: dict[str, Any], ctx: AgentDeps) -> None:
        """按 agent.yaml 配置动态导入并实例化所有 Agent。"""
        agents_cfg = config.get("agents", {})
        for name, spec in agents_cfg.items():
            cls_path = spec.get("class", "")
            if not cls_path:
                continue
            module_path, cls_name = cls_path.rsplit(".", 1)
            module = importlib.import_module(module_path)
            cls = getattr(module, cls_name)
            agent = cls(ctx)
            if not agent.name:
                agent.name = name
            self.register(agent)
