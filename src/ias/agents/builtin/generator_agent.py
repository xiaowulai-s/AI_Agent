"""GeneratorAgent —— 接收架构变量，生成项目并落盘。

从 task.params 获取 variables 和 workspace 路径，调用 ProjectGenerator
渲染模板、生成协议解析器、写入 workspace 目录。
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from ias.agents.base import Agent, AgentResult
from ias.generator.generator import ProjectGenerator

logger = logging.getLogger(__name__)


class GeneratorAgent(Agent):
    name = "generator"
    role = "项目生成器"

    async def run(self, task: Any) -> AgentResult:
        params = getattr(task, "params", {})
        variables: dict[str, Any] = params.get("variables", {})
        workspace = params.get("workspace", "workspace")
        use_modbus = bool(variables.get("use_modbus", True))

        workspace_path = Path(workspace)
        workspace_path.mkdir(parents=True, exist_ok=True)

        artifacts: list[str] = []
        main_py_code = variables.get("main_py_code")

        logger.info("=" * 60)
        logger.info("GeneratorAgent 开始执行")
        logger.info("=" * 60)
        logger.info("📋 工作区: %s", workspace_path)
        logger.info("📋 模板: %s", variables.get("template", "unknown"))

        # 策略 1: 优先使用 LLM 生成的完整代码
        llm_wrote_main = False
        if main_py_code and isinstance(main_py_code, str) and len(main_py_code) > 100:
            try:
                logger.info("💾 阶段 1/2: 写入 LLM 生成的 main.py (%d 字符)", len(main_py_code))
                main_py_path = workspace_path / "main.py"
                main_py_path.write_text(main_py_code, encoding="utf-8")
                artifacts.append("main.py")
                llm_wrote_main = True
                logger.info("✓ main.py 写入成功 (%d 字节)", len(main_py_code))
            except Exception as e:
                logger.error("✗ Generator 写入 main.py 失败: %s", e)
                # 回退到模板渲染
                main_py_code = None

        # 策略 2: 生成其他项目文件
        knowledge = self.ctx.knowledge
        if knowledge is None:
            if not llm_wrote_main:
                return AgentResult(ok=False, error="knowledge bundle not configured")
            # 至少写入了 main.py，可以返回
        else:
            gen = ProjectGenerator(
                templates=knowledge.templates,
                protocols=knowledge.protocols,
            )

            try:
                # 如果 LLM 已生成 main.py，从模板文件列表中排除它
                if llm_wrote_main:
                    logger.info("💾 阶段 2/2: 生成其他项目文件...")
                    template_name = variables.get("template", "pyside6_basic")
                    files_dir = knowledge.templates._dir / template_name / "files"
                    manifest = knowledge.templates.load(template_name)

                    from jinja2 import Environment, FileSystemLoader, StrictUndefined
                    jinja = Environment(
                        loader=FileSystemLoader(str(files_dir)),
                        autoescape=False,
                        keep_trailing_newline=True,
                        undefined=StrictUndefined,
                    )

                    # 渲染除 main.py 外的所有文件
                    file_count = 0
                    for rel_path in manifest.files:
                        if rel_path == "main.py.j2":
                            continue  # 跳过 main.py 模板
                        output_path = rel_path.removesuffix(".j2")
                        template = jinja.get_template(rel_path)
                        content = template.render(**variables)
                        full = workspace_path / output_path
                        full.parent.mkdir(parents=True, exist_ok=True)
                        full.write_text(content, encoding="utf-8")
                        artifacts.append(output_path)
                        file_count += 1
                        logger.info("  ✓ 写入: %s", output_path)

                    logger.info("✓ 模板文件生成完成: %d 个文件", file_count)

                    # 创建骨架目录
                    for d in knowledge.templates.get_skeleton_dirs(template_name):
                        (workspace_path / d).mkdir(parents=True, exist_ok=True)

                    # 可选：生成协议解析器
                    if use_modbus:
                        logger.info("📡 生成 Modbus 协议解析器...")
                        parser_code = knowledge.protocols.generate_parser("modbus_tcp")
                        proto_dir = workspace_path / "protocol"
                        proto_dir.mkdir(parents=True, exist_ok=True)
                        proto_path = proto_dir / "parser.py"
                        proto_path.write_text(parser_code, encoding="utf-8")
                        artifacts.append("protocol/parser.py")
                        logger.info("✓ 协议解析器生成完成")
                else:
                    # 使用 LLM 生成完整项目
                    logger.info("💾 使用模板生成完整项目...")
                    artifacts = gen.generate(
                        variables=variables,
                        workspace=workspace_path,
                        use_modbus=use_modbus,
                    )
            except Exception as e:
                logger.error("✗ Generator 生成其他文件失败: %s", e)
                if not llm_wrote_main:
                    return AgentResult(ok=False, error=str(e))

        logger.info("=" * 60)
        logger.info("✓ Generator 完成: 落盘 %d 个文件到 %s", len(artifacts), workspace_path)
        logger.info("=" * 60)
        return AgentResult(ok=True, artifacts=artifacts)
