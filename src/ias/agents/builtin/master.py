"""MasterAgent —— 编排 architect → generator 两步管线。

直接调用 ArchitectAgent 分析需求、GeneratorAgent 生成项目，
不经过 WorkflowEngine（工作流不支持节点间结果传递）。
"""

from __future__ import annotations

import logging
from typing import Any

from ias.agents.base import Agent, AgentResult
from ias.agents.builtin.architect_agent import ArchitectAgent
from ias.agents.builtin.generator_agent import GeneratorAgent
from ias.planner.task import Task

logger = logging.getLogger(__name__)


class MasterAgent(Agent):
    name = "master"
    role = "Master Agent"

    def __init__(self, ctx: Any) -> None:
        super().__init__(ctx)
        self._architect = ArchitectAgent(ctx)
        self._generator = GeneratorAgent(ctx)

    async def run(self, task: Any) -> AgentResult:
        params = getattr(task, "params", {})
        requirement = params.get("requirement", "")
        workspace = params.get("workspace", "workspace")

        if not requirement:
            return AgentResult(ok=False, error="master: 缺少 requirement 参数")

        logger.info("MasterAgent 启动: %s", requirement[:60])

        # Step 1: Architect 分析需求 → 输出项目变量
        logger.info("=" * 60)
        logger.info("阶段 1/3: 需求分析")
        logger.info("=" * 60)
        arch_task = Task(
            id="arch",
            title="架构分析",
            agent="architect",
            params={"requirement": requirement},
        )
        arch_result = await self._architect.run(arch_task)
        if not arch_result.ok:
            logger.error("Architect 失败: %s", arch_result.error)
            return AgentResult(
                ok=False, error=f"Architect 失败: {arch_result.error}"
            )
        logger.info("✓ 需求分析完成")

        # Step 2: Generator 生成项目 → 落盘
        logger.info("=" * 60)
        logger.info("阶段 2/3: 代码生成")
        logger.info("=" * 60)
        variables: dict[str, Any] = arch_result.data
        gen_task = Task(
            id="gen",
            title="项目生成",
            agent="generator",
            params={"variables": variables, "workspace": workspace},
        )
        gen_result = await self._generator.run(gen_task)

        if gen_result.ok:
            logger.info("=" * 60)
            logger.info("阶段 3/3: 项目完成")
            logger.info("=" * 60)
            logger.info(
                "✓ MasterAgent 完成: 生成 %d 个文件", len(gen_result.artifacts)
            )
        else:
            logger.error("Generator 失败: %s", gen_result.error)

        return gen_result
