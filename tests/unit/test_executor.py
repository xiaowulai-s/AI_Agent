"""Executor 单元测试。"""

from __future__ import annotations

import asyncio

import pytest

from ias.agents.base import AgentResult
from ias.executor.checkpoint import CheckpointStore
from ias.executor.executor import Executor
from ias.executor.retry import with_retry
from ias.executor.timeout import with_timeout
from ias.planner.task import Task
from ias.repository.sqlite import get_connection
from ias.workflow.dag import DAG
from ias.workflow.node import Node


def _node(tid: str, deps: list[str] | None = None) -> Node:
    return Node(task=Task(id=tid, title=tid, agent="a", dependencies=deps or []))


# ---- with_timeout ----


async def test_timeout_triggers():
    async def slow():
        await asyncio.sleep(1)
        return "done"

    with pytest.raises(asyncio.TimeoutError):
        await with_timeout(slow(), 0.05)


async def test_timeout_success():
    async def fast():
        return "ok"

    result = await with_timeout(fast(), 1.0)
    assert result == "ok"


# ---- with_retry ----


async def test_retry_succeeds_after_failures():
    calls = 0

    async def flaky():
        nonlocal calls
        calls += 1
        if calls < 3:
            raise ValueError("fail")
        return AgentResult(ok=True, data="recovered")

    result = await with_retry(flaky, max_attempts=3, backoff_base=0.01)
    assert calls == 3
    assert result.ok
    assert result.data == "recovered"


async def test_retry_exhausted():
    async def always_fail():
        raise ValueError("permanent")

    with pytest.raises(ValueError, match="permanent"):
        await with_retry(always_fail, max_attempts=2, backoff_base=0.01)


# ---- Executor ----


async def test_executor_retries_then_succeeds():
    dag = DAG()
    dag.add_node(_node("t1"))

    call_count = 0

    async def dispatch(node):  # type: ignore[no-untyped-def]
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise RuntimeError("transient")
        return AgentResult(ok=True, data=node.task.id)

    exe = Executor(timeout_seconds=5, max_attempts=3, backoff_base=0.01)
    results = await exe.execute(dag, dispatch)
    assert results["t1"].ok
    assert call_count == 3


async def test_executor_checkpoint_recovery():
    conn = get_connection(":memory:")
    cp = CheckpointStore(conn)

    dag = DAG()
    dag.add_node(_node("t1"))
    dag.add_node(_node("t2", ["t1"]))
    dag.add_edge("t1", "t2")

    # 第一次执行
    call_log: list[str] = []

    async def dispatch(node):  # type: ignore[no-untyped-def]
        call_log.append(node.task.id)
        return AgentResult(ok=True, data=node.task.id)

    exe = Executor(checkpoint=cp, max_attempts=1)
    results1 = await exe.execute(dag, dispatch)
    assert len(results1) == 2
    assert len(call_log) == 2

    # 第二次执行——应全部从 checkpoint 跳过
    call_log.clear()
    results2 = await exe.execute(dag, dispatch)
    assert len(results2) == 2
    assert len(call_log) == 0  # 没有重新调用 dispatch


async def test_executor_timeout():
    dag = DAG()
    dag.add_node(_node("t1"))

    async def slow_dispatch(node):  # type: ignore[no-untyped-def]
        await asyncio.sleep(1)
        return AgentResult(ok=True)

    exe = Executor(timeout_seconds=0.05, max_attempts=1)
    with pytest.raises(asyncio.TimeoutError):
        await exe.execute(dag, slow_dispatch)
