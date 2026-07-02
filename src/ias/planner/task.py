"""Task / TaskTree —— 任务与任务树数据模型。

字段与 MockProvider.DEFAULT_TASK_TREE 及 planner prompt 的 JSON 格式对齐：
id / title / description / agent / dependencies。
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    SKIPPED = "skipped"


class Task(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    description: str = ""
    agent: str
    dependencies: list[str] = Field(default_factory=list)
    priority: int = 0
    status: TaskStatus = TaskStatus.PENDING
    params: dict[str, Any] = Field(default_factory=dict)


class TaskTree(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tasks: list[Task]

    def get(self, task_id: str) -> Task | None:
        return next((t for t in self.tasks if t.id == task_id), None)

    def roots(self) -> list[Task]:
        """返回无依赖的根任务。"""
        return [t for t in self.tasks if not t.dependencies]

    def topological_order(self) -> list[Task]:
        """按依赖拓扑序返回任务列表（Kahn 算法）。"""
        in_degree = {t.id: len(t.dependencies) for t in self.tasks}
        task_map = {t.id: t for t in self.tasks}
        dependents: dict[str, list[str]] = {t.id: [] for t in self.tasks}
        for t in self.tasks:
            for dep in t.dependencies:
                if dep in dependents:
                    dependents[dep].append(t.id)

        queue = [tid for tid, deg in in_degree.items() if deg == 0]
        result: list[Task] = []
        while queue:
            tid = queue.pop(0)
            result.append(task_map[tid])
            for child in dependents.get(tid, []):
                in_degree[child] -= 1
                if in_degree[child] == 0:
                    queue.append(child)
        return result
