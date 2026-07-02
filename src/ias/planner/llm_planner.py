"""LLMPlanner —— 调用 LLM 拆解需求为 TaskTree。

流程：渲染 planner prompt → provider.chat(response_format="json") → JSON 解析 → pydantic 校验。
解析或校验失败抛 PlannerError。
"""

from __future__ import annotations

import json
import logging

from ias.core.exceptions import PlannerError
from ias.planner.planner import Planner
from ias.planner.task import TaskTree
from ias.prompts.manager import PromptManager
from ias.providers.messages import ChatMessage, Role
from ias.providers.router import ProviderRouter

logger = logging.getLogger(__name__)


class LLMPlanner(Planner):
    def __init__(self, provider: ProviderRouter, prompts: PromptManager) -> None:
        self._provider = provider
        self._prompts = prompts

    async def plan(self, requirement: str) -> TaskTree:
        rendered = self._prompts.render("planner", {"requirement": requirement})
        messages = [ChatMessage(role=Role.USER, content=rendered)]

        response = await self._provider.chat(messages, response_format="json")

        try:
            data = json.loads(response.content)
        except json.JSONDecodeError as e:
            raise PlannerError(f"LLM 返回非 JSON: {e}") from e

        try:
            tree = TaskTree.model_validate(data)
        except Exception as e:
            raise PlannerError(f"TaskTree 校验失败: {e}") from e

        logger.info("Planner 生成 %d 个任务", len(tree.tasks))
        return tree
