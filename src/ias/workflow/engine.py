"""WorkflowEngine —— 从 TaskTree 构建 DAG 并调度执行。

build()：按 depends_on 建边，关联 AgentRegistry 中的 Agent。
execute()：经 Scheduler 分层并行执行，返回每节点结果。
"""

from __future__ import annotations

import logging

from ias.agents.base import AgentResult
from ias.agents.registry import AgentRegistry
from ias.planner.task import TaskTree
from ias.workflow.dag import DAG
from ias.workflow.node import Node
from ias.workflow.scheduler import DoneCallback, Scheduler

logger = logging.getLogger(__name__)


class WorkflowEngine:
    def __init__(self, registry: AgentRegistry) -> None:
        self._registry = registry
        self._scheduler = Scheduler()

    def build(self, tree: TaskTree) -> DAG:
        dag = DAG()
        for task in tree.tasks:
            agent = self._registry.get(task.agent)
            dag.add_node(Node(task=task, agent=agent))
        for task in tree.tasks:
            for dep in task.dependencies:
                dag.add_edge(dep, task.id)
        dag.validate()
        return dag

    async def execute(
        self,
        dag: DAG,
        on_node_done: DoneCallback | None = None,
    ) -> dict[str, AgentResult]:
        return await self._scheduler.execute(dag, self._dispatch, on_node_done)

    async def _dispatch(self, node: Node) -> AgentResult:
        if node.agent is None:
            return AgentResult(ok=False, error=f"No agent for: {node.task.agent}")
        node.status = "running"
        try:
            result = await node.agent.run(node.task)
        except Exception as e:
            logger.exception("Node %s failed", node.task.id)
            node.status = "failed"
            return AgentResult(ok=False, error=str(e))
        node.status = "done" if result.ok else "failed"
        node.result = result
        return result
