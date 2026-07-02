"""DAG —— 有向无环图。

提供节点/边管理、Kahn 拓扑分层（同层可并行）、环检测。
"""

from __future__ import annotations

from ias.core.exceptions import CircularDependency, WorkflowError
from ias.workflow.node import Node


class DAG:
    def __init__(self) -> None:
        self._nodes: dict[str, Node] = {}

    def add_node(self, node: Node) -> None:
        self._nodes[node.task.id] = node

    def add_edge(self, from_id: str, to_id: str) -> None:
        if from_id not in self._nodes:
            raise WorkflowError(f"Node not found: {from_id}")
        if to_id not in self._nodes:
            raise WorkflowError(f"Node not found: {to_id}")
        self._nodes[from_id].out_edges.add(to_id)
        self._nodes[to_id].in_edges.add(from_id)

    def get(self, node_id: str) -> Node | None:
        return self._nodes.get(node_id)

    @property
    def nodes(self) -> dict[str, Node]:
        return self._nodes

    def topological_layers(self) -> list[list[str]]:
        """Kahn 算法分层：返回可并行执行的层列表。"""
        in_degree = {nid: len(n.in_edges) for nid, n in self._nodes.items()}
        layers: list[list[str]] = []
        remaining = set(in_degree.keys())

        while remaining:
            layer = [nid for nid in remaining if in_degree[nid] == 0]
            if not layer:
                raise CircularDependency("DAG 存在环，无法拓扑分层")
            layers.append(layer)
            for nid in layer:
                remaining.discard(nid)
                for out in self._nodes[nid].out_edges:
                    in_degree[out] -= 1
        return layers

    def detect_cycle(self) -> bool:
        try:
            self.topological_layers()
        except CircularDependency:
            return True
        return False

    def validate(self) -> None:
        if self.detect_cycle():
            raise CircularDependency("DAG 存在环")
