"""MasterAgent —— 编排 architect → generator 两步管线。

直接调用 ArchitectAgent 分析需求、集成 Generator 生成项目，
不经过 WorkflowEngine（工作流不支持节点间结果传递）。

v1.1 变更：
- 移除独立 GeneratorAgent，集成文件生成逻辑
- 增强工具调用能力（edit/grep/glob/bash）
- 改进错误处理和日志
"""

from __future__ import annotations

import json
import logging
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from ias.agents.base import Agent, AgentResult
from ias.agents.builtin.architect_agent import ArchitectAgent
from ias.generator.generator import ProjectGenerator
from ias.planner.task import Task

logger = logging.getLogger(__name__)


class MasterAgent(Agent):
    name = "master"
    role = "Master Agent"

    def __init__(self, ctx: Any) -> None:
        super().__init__(ctx)
        self._architect = ArchitectAgent(ctx)
        self._progress_emitter = None

    def set_progress_emitter(self, emitter: Any) -> None:
        """设置进度发射器。"""
        self._progress_emitter = emitter
        # 传递给 ArchitectAgent
        self._architect.set_progress_emitter(emitter)

    async def run(self, task: Any) -> AgentResult:
        params = getattr(task, "params", {})
        requirement = params.get("requirement", "")
        workspace = params.get("workspace", "workspace")
        iterate = params.get("iterate", False)  # 是否迭代模式

        if not requirement:
            return AgentResult(ok=False, error="master: 缺少 requirement 参数")

        workspace_path = Path(workspace)
        workspace_path.mkdir(parents=True, exist_ok=True)

        logger.info("MasterAgent 启动: %s", requirement[:60])
        logger.info("工作区: %s", workspace_path)
        logger.info("迭代模式: %s", iterate)

        # 发射启动信号
        if self._progress_emitter:
            self._progress_emitter.stage_start("MasterAgent", f"开始执行: {requirement[:50]}")

        # Step 1: Architect 分析需求 → 输出项目变量
        logger.info("=" * 60)
        logger.info("阶段 1/3: 需求分析")
        logger.info("=" * 60)

        if self._progress_emitter:
            self._progress_emitter.stage_start("需求分析", "正在分析需求结构...")
        arch_task = Task(
            id="arch",
            title="架构分析",
            agent="architect",
            params={"requirement": requirement},
        )

        import asyncio
        try:
            async with asyncio.timeout(300):  # 5 分钟超时
                arch_result = await self._architect.run(arch_task)
        except asyncio.TimeoutError:
            logger.error("Architect 超时（300秒）")
            return AgentResult(ok=False, error="Architect 超时，请检查网络连接或稍后重试")

        if not arch_result.ok:
            logger.error("Architect 失败: %s", arch_result.error)
            if self._progress_emitter:
                self._progress_emitter.error(f"Architect 失败: {arch_result.error}")
            return AgentResult(
                ok=False, error=f"Architect 失败: {arch_result.error}"
            )
        logger.info("✓ 需求分析完成")

        # 发射阶段 1 完成信号
        if self._progress_emitter:
            self._progress_emitter.stage_complete("需求分析", "需求分析完成")

        # Step 2: 生成项目（直接集成 Generator 逻辑）
        logger.info("=" * 60)
        logger.info("阶段 2/3: 代码生成")
        logger.info("=" * 60)

        if self._progress_emitter:
            self._progress_emitter.stage_start("代码生成", "正在生成项目文件...")

        variables: dict[str, Any] = arch_result.data

        artifacts: list[str] = []
        main_py_code = variables.get("main_py_code")

        # 策略 1: 优先使用 LLM 生成的完整代码
        llm_wrote_main = False
        if main_py_code and isinstance(main_py_code, str) and len(main_py_code) > 100:
            try:
                logger.info("💾 写入 LLM 生成的 main.py (%d 字符)", len(main_py_code))
                main_py_path = workspace_path / "main.py"
                main_py_path.write_text(main_py_code, encoding="utf-8")
                artifacts.append("main.py")
                llm_wrote_main = True
                logger.info("✓ main.py 写入成功")
            except Exception as e:
                logger.error("✗ 写入 main.py 失败: %s", e, exc_info=True)
                logger.warning("回退到模板渲染策略")
                main_py_code = None

        # 策略 2: 生成其他项目文件（使用模板）
        if not llm_wrote_main or variables.get("use_template", False):
            try:
                if llm_wrote_main:
                    # LLM 已生成 main.py，仅生成其他模板文件
                    logger.info("💾 生成其他项目文件...")
                    template_name = variables.get("template", "pyside6_basic")
                    use_modbus = variables.get("use_modbus", True)

                    # 获取知识库
                    knowledge = self.ctx.knowledge
                    if knowledge:
                        files_dir = knowledge.templates._dir / template_name / "files"
                        manifest = knowledge.templates.load(template_name)

                        if manifest and hasattr(manifest, 'files'):
                            from jinja2 import Environment, FileSystemLoader, StrictUndefined
                            jinja = Environment(
                                loader=FileSystemLoader(str(files_dir)),
                                autoescape=False,
                                keep_trailing_newline=True,
                                undefined=StrictUndefined,
                            )

                            # 渲染除 main.py 外的所有文件
                            for rel_path in manifest.files:
                                if rel_path == "main.py.j2":
                                    continue
                                output_path = rel_path.removesuffix(".j2")
                                template = jinja.get_template(rel_path)
                                content = template.render(**variables)
                                full = workspace_path / output_path
                                full.parent.mkdir(parents=True, exist_ok=True)
                                full.write_text(content, encoding="utf-8")
                                artifacts.append(output_path)
                                logger.info("  ✓ 写入: %s", output_path)
                else:
                    # LLM 未生成 main.py，使用完整模板渲染
                    logger.info("使用模板渲染完整项目...")
                    use_modbus = variables.get("use_modbus", True)

                    knowledge = self.ctx.knowledge
                    if knowledge:
                        gen = ProjectGenerator(
                            templates=knowledge.templates,
                            protocols=knowledge.protocols,
                        )
                        artifacts.extend(gen.generate(
                            variables=variables,
                            workspace=workspace_path,
                            use_modbus=use_modbus,
                        ))
                    else:
                        logger.warning("知识库未配置，无法使用模板")

            except Exception as e:
                logger.error("✗ 生成其他文件失败: %s", e, exc_info=True)
                if not llm_wrote_main:
                    return AgentResult(ok=False, error=str(e))
                # 至少写入了 main.py，可以部分成功

        # Step 3: 项目完成
        logger.info("=" * 60)
        logger.info("✓ 阶段 3/3: 项目完成")
        logger.info("=" * 60)
        logger.info(
            "✓ MasterAgent 完成: 生成 %d 个文件", len(artifacts)
        )
        for artifact in artifacts:
            logger.info("  - %s", artifact)

        # 发射阶段 2 和 3 完成信号
        if self._progress_emitter:
            self._progress_emitter.stage_complete("代码生成", f"已生成 {len(artifacts)} 个文件")
            self._progress_emitter.stage_complete("MasterAgent", "项目生成完成")

        return AgentResult(ok=True, artifacts=artifacts)
