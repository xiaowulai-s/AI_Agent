"""Node —— DAG 节点，包装 Task 与对应 Agent。"""

from __future__ import annotations

from dataclasses import dataclass, field

from ias.agents.base import Agent, AgentResult
from ias.planner.task import Task


@dataclass
class Node:
    task: Task
    agent: Agent | None = None
    status: str = "pending"
    result: AgentResult | None = None
    in_edges: set[str] = field(default_factory=set)
    out_edges: set[str] = field(default_factory=set)
