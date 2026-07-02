"""WorkflowEngine 单元测试。"""

from __future__ import annotations

import asyncio

import pytest

from ias.agents.base import Agent, AgentResult
from ias.agents.registry import AgentRegistry
from ias.core.exceptions import CircularDependency
from ias.planner.task import Task, TaskTree
from ias.workflow.dag import DAG
from ias.workflow.engine import WorkflowEngine
from ias.workflow.node import Node
from ias.workflow.scheduler import Scheduler


class _CountingAgent(Agent):
    """记录执行顺序的测试 Agent。"""

    def __init__(self, name: str, results: list[str]) -> None:
        self.name = name
        self.role = "test"
        self._results = results

    async def run(self, task):  # type: ignore[no-untyped-def]
        self._results.append(task.id)
        return AgentResult(ok=True, data=task.id)


def _make_task(tid: str, deps: list[str] | None = None) -> Task:
    return Task(id=tid, title=tid, agent="agent", dependencies=deps or [])


# ---- DAG ----


def test_dag_topological_layers():
    dag = DAG()
    dag.add_node(Node(task=_make_task("a")))
    dag.add_node(Node(task=_make_task("b")))
    dag.add_node(Node(task=_make_task("c", ["a", "b"])))
    dag.add_edge("a", "c")
    dag.add_edge("b", "c")
    layers = dag.topological_layers()
    assert len(layers) == 2
    assert set(layers[0]) == {"a", "b"}
    assert layers[1] == ["c"]


def test_dag_cycle_detection():
    dag = DAG()
    dag.add_node(Node(task=_make_task("a")))
    dag.add_node(Node(task=_make_task("b")))
    dag.add_edge("a", "b")
    dag.add_edge("b", "a")
    assert dag.detect_cycle() is True
    with pytest.raises(CircularDependency):
        dag.validate()


# ---- Scheduler ----


async def test_scheduler_parallel_execution():
    """同层节点应并行执行。"""
    dag = DAG()
    dag.add_node(Node(task=_make_task("a")))
    dag.add_node(Node(task=_make_task("b")))
    dag.add_node(Node(task=_make_task("c", ["a", "b"])))
    dag.add_edge("a", "c")
    dag.add_edge("b", "c")

    start_times: dict[str, float] = {}

    async def dispatch(node):  # type: ignore[no-untyped-def]
        start_times[node.task.id] = asyncio.get_event_loop().time()
        await asyncio.sleep(0.05)
        return AgentResult(ok=True)

    sched = Scheduler()
    results = await sched.execute(dag, dispatch)
    assert len(results) == 3
    # a 和 b 应近乎同时开始（同层并行）
    assert abs(start_times["a"] - start_times["b"]) < 0.03


# ---- WorkflowEngine ----


async def test_engine_build_and_execute():
    results_log: list[str] = []
    agent = _CountingAgent("agent", results_log)
    reg = AgentRegistry()
    reg.register(agent)

    tree = TaskTree(
        tasks=[
            _make_task("t1"),
            _make_task("t2", ["t1"]),
            _make_task("t3", ["t1"]),
            _make_task("t4", ["t2", "t3"]),
        ]
    )

    engine = WorkflowEngine(reg)
    dag = engine.build(tree)
    result_map = await engine.execute(dag)

    assert len(result_map) == 4
    assert all(r.ok for r in result_map.values())
    # t1 必须在 t2/t3 之前
    assert results_log.index("t1") < results_log.index("t2")
    assert results_log.index("t1") < results_log.index("t3")
    # t4 必须最后
    assert results_log[-1] == "t4"


async def test_engine_missing_agent():
    reg = AgentRegistry()
    tree = TaskTree(tasks=[_make_task("t1")])
    engine = WorkflowEngine(reg)
    dag = engine.build(tree)
    result_map = await engine.execute(dag)
    assert not result_map["t1"].ok
    assert "No agent" in result_map["t1"].error
