"""Executor —— 超时/重试/断点恢复的 DAG 执行器。

每节点 with_timeout(with_retry(dispatch))，成功写 checkpoint，重启跳过已完成节点。
分层并行（同层 asyncio.gather），层间串行。
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable

from ias.agents.base import AgentResult
from ias.executor.checkpoint import CheckpointStore
from ias.executor.retry import with_retry
from ias.executor.timeout import with_timeout
from ias.workflow.dag import DAG
from ias.workflow.node import Node

logger = logging.getLogger(__name__)


class Executor:
    def __init__(
        self,
        timeout_seconds: float = 60,
        max_attempts: int = 3,
        backoff_base: float = 1.0,
        checkpoint: CheckpointStore | None = None,
    ) -> None:
        self._timeout = timeout_seconds
        self._max_attempts = max_attempts
        self._backoff_base = backoff_base
        self._checkpoint = checkpoint

    async def execute(
        self,
        dag: DAG,
        dispatch_fn: Callable[[Node], Awaitable[AgentResult]],
    ) -> dict[str, AgentResult]:
        results: dict[str, AgentResult] = {}
        for layer in dag.topological_layers():
            coros = [
                self._run_node(dag.get(nid), dispatch_fn, results) for nid in layer
            ]
            await asyncio.gather(*coros)
        return results

    async def _run_node(
        self,
        node: Node | None,
        dispatch_fn: Callable[[Node], Awaitable[AgentResult]],
        results: dict[str, AgentResult],
    ) -> None:
        if node is None:
            return

        # 断点恢复：跳过已完成节点
        if self._checkpoint and self._checkpoint.is_done(node.task.id):
            cp = self._checkpoint.load(node.task.id)
            if cp is not None:
                logger.info("Checkpoint hit, skipping %s", node.task.id)
                results[node.task.id] = cp
                return

        async def attempt() -> AgentResult:
            return await with_timeout(dispatch_fn(node), self._timeout)

        result = await with_retry(
            attempt, max_attempts=self._max_attempts, backoff_base=self._backoff_base
        )
        results[node.task.id] = result
        if self._checkpoint:
            self._checkpoint.save(node.task.id, "done", result)
