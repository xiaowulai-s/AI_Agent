"""Scheduler —— 按拓扑层并行执行 DAG 节点。

同层节点 asyncio.gather 并行，层间串行等待。
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

from ias.agents.base import AgentResult
from ias.workflow.dag import DAG
from ias.workflow.node import Node

DispatchFn = Callable[[Node], Awaitable[AgentResult]]
DoneCallback = Callable[[Node, AgentResult], Awaitable[None]]


class Scheduler:
    async def execute(
        self,
        dag: DAG,
        dispatch_fn: DispatchFn,
        on_node_done: DoneCallback | None = None,
    ) -> dict[str, AgentResult]:
        results: dict[str, AgentResult] = {}
        for layer in dag.topological_layers():
            coros = [
                self._run_node(dag.get(nid), dispatch_fn, on_node_done, results)
                for nid in layer
            ]
            await asyncio.gather(*coros)
        return results

    async def _run_node(
        self,
        node: Node | None,
        dispatch_fn: DispatchFn,
        on_node_done: DoneCallback | None,
        results: dict[str, AgentResult],
    ) -> None:
        if node is None:
            return
        result = await dispatch_fn(node)
        results[node.task.id] = result
        if on_node_done:
            await on_node_done(node, result)
