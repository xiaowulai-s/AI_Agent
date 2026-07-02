"""Planner 抽象基类 —— 需求 → 任务树。"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ias.planner.task import TaskTree


class Planner(ABC):
    @abstractmethod
    async def plan(self, requirement: str) -> TaskTree:
        """将自然语言需求拆解为 TaskTree。"""
