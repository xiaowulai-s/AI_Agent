"""ArchitectAgent —— 分析需求，输出项目变量和完整代码。

调用 invoke_llm("architect") 获取 LLM 返回的项目变量 JSON，
校验必需字段后返回 AgentResult(data=variables)。
同时调用 invoke_llm("architect_code") 生成完整的 main.py 代码。
离线模式下 MockProvider 返回 DEFAULT_ARCHITECT_VARS 和占位符代码。
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any

from ias.agents.base import Agent, AgentResult

logger = logging.getLogger(__name__)

_REQUIRED_FIELDS = ("project_name", "template")


class ArchitectAgent(Agent):
    name = "architect"
    role = "工业软件架构师"

    async def run(self, task: Any) -> AgentResult:
        requirement = ""
        if hasattr(task, "params"):
            requirement = task.params.get("requirement", "")
        if not requirement:
            requirement = str(task)

        logger.info("=" * 60)
        logger.info("ArchitectAgent 开始执行")
        logger.info("=" * 60)
        logger.info("📋 需求长度: %d 字符", len(requirement))

        try:
            logger.info("💭 阶段 1/2: 分析需求结构...")
            resp = await self.invoke_llm(
                "architect", response_format="json", requirement=requirement
            )
            logger.info("✓ LLM 响应收到 (%d 字符)", len(resp.content))
            variables = json.loads(resp.content)
            logger.info("✓ JSON 解析成功")
        except json.JSONDecodeError as e:
            logger.error("✗ Architect LLM 返回非 JSON: %s", e)
            return AgentResult(ok=False, error=f"architect JSON 解析失败: {e}")
        except Exception as e:
            logger.error("✗ Architect invoke_llm 失败: %s", e)
            return AgentResult(ok=False, error=str(e))

        for field in _REQUIRED_FIELDS:
            if field not in variables:
                return AgentResult(ok=False, error=f"architect 缺少必需字段: {field}")

        # 填充可选字段的默认值
        if "app_title" not in variables or not variables.get("app_title"):
            variables["app_title"] = variables.get("project_name", "Industrial App").replace("_", " ").title()
        author = variables.get("author", "")
        if not author or author.lower() in ("default", "developer", "none", "user") or len(author) > 20:
            variables["author"] = "IAS"
        if "description" not in variables or not variables.get("description"):
            variables["description"] = variables.get("app_title", "Industrial Application")

        logger.info("=" * 60)
        logger.info("✓ 需求分析完成")
        logger.info("📦 项目名称: %s", variables.get("project_name"))
        logger.info("📦 应用标题: %s", variables.get("app_title"))
        logger.info("=" * 60)

        # 步骤 2: 生成完整代码
        try:
            logger.info("💭 阶段 2/2: 生成完整代码...")
            logger.info("⏳ 调用 LLM 生成代码（预计 10-30 秒）")
            logger.info("Calling invoke_llm with prompt_id=architect_code, requirement=%s, project_name=%s, app_title=%s",
                       requirement[:50], variables.get("project_name", ""), variables.get("app_title", ""))
            code_resp = await self.invoke_llm(
                "architect_code",
                response_format="text",
                requirement=requirement,
                project_name=variables.get("project_name", ""),
                app_title=variables.get("app_title", ""),
            )
            logger.info("✓ LLM 代码响应收到: model=%s, length=%d, finish_reason=%s",
                       code_resp.model, len(code_resp.content), code_resp.finish_reason)
            logger.info("📊 代码预览 (前 300 字符): %s", code_resp.content[:300])
            code = code_resp.content.strip()

            # 清理 markdown 代码块标记
            # 匹配 ```python ... ``` 或 ``` ... ```
            if code.startswith("```"):
                # 移除开头的 ```python 或 ```
                lines = code.split('\n')
                # 跳过第一行（``` 或 ```python）
                lines = lines[1:]
                # 如果最后一行是 ```，移除它
                if lines and lines[-1].strip() == '```':
                    lines = lines[:-1]
                code = '\n'.join(lines)

            variables["main_py_code"] = code.strip()
            logger.info("✓ 代码清理完成")
            logger.info("=" * 60)
            logger.info("✓ 代码生成完成: %d 字符", len(variables["main_py_code"]))
            logger.info("📊 代码预览 (后 200 字符): %s", variables["main_py_code"][-200:])
            logger.info("=" * 60)
        except Exception as e:
            logger.error("✗ Architect 代码生成失败: %s", e)
            # 不阻断流程，Generator 会回退到模板渲染
            variables["main_py_code"] = None

        return AgentResult(ok=True, data=variables)
