"""需求自动提取器 (Requirement Extractor)

从自然语言需求中自动识别和提取结构化信息。

功能：
- 识别项目类型
- 提取功能特性
- 识别通信协议
- 分析技术栈
- 提取约束条件
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from typing import Any

from ias.providers.router import ProviderRouter
from ias.providers.messages import ChatMessage, Role
from ias.knowledge.requirement_templates import TEMPLATES

logger = logging.getLogger(__name__)


@dataclass
class ExtractedRequirements:
    """提取的需求结构。"""

    # 项目类型
    project_type: str | None = None
    project_type_confidence: float = 0.0

    # 功能特性
    functionalities: list[str] = field(default_factory=list)

    # 通信协议
    protocols: list[str] = field(default_factory=list)

    # 技术栈
    tech_stack: list[str] = field(default_factory=list)

    # 约束条件
    constraints: list[str] = field(default_factory=list)

    # 关键词
    keywords: list[str] = field(default_factory=list)

    # 原始需求
    raw_requirement: str = ""

    # 匹配的模板
    matched_template_id: str | None = None
    template_match_score: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "project_type": self.project_type,
            "project_type_confidence": self.project_type_confidence,
            "functionalities": self.functionalities,
            "protocols": self.protocols,
            "tech_stack": self.tech_stack,
            "constraints": self.constraints,
            "keywords": self.keywords,
            "raw_requirement": self.raw_requirement,
            "matched_template_id": self.matched_template_id,
            "template_match_score": self.template_match_score,
        }

    def to_json(self) -> str:
        """转换为 JSON 字符串。"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


class RequirementExtractor:
    """需求提取器。

    从自然语言中提取结构化需求。

    使用方式：
        extractor = RequirementExtractor()
        requirements = await extractor.extract("开发一个支持 Modbus TCP 的 SF6 监测软件")
    """

    def __init__(self, use_llm: bool = True):
        """初始化提取器。

        Args:
            use_llm: 是否使用 LLM 进行需求分析（更准确但需要 API）
        """
        self.use_llm = use_llm
        self._provider: ProviderRouter | None = None

        # 协议关键词映射
        self._protocol_keywords = {
            "modbus": ["modbus", "modbus_tcp", "modbus_rtu"],
            "mqtt": ["mqtt"],
            "iec61850": ["iec61850", "iec 61850", "iec-61850"],
            "opcua": ["opcua", "opc ua", "opc-ua"],
            "tcp": ["tcp", "socket"],
            "serial": ["串口", "serial", "rs232", "rs485"],
        }

        # 技术栈关键词
        self._tech_keywords = {
            "pyside6": ["pyside6", "qt", "gui", "界面"],
            "pandas": ["pandas", "数据分析", "数据处理"],
            "matplotlib": ["matplotlib", "图表", "绘图", "曲线"],
            "pyqtgraph": ["pyqtgraph", "实时曲线"],
            "sqlite": ["sqlite", "数据库", "存储"],
            "pymodbus": ["pymodbus", "modbus 库"],
        }

        # 功能关键词
        self._functionality_keywords = {
            "realtime_display": ["实时显示", "实时数据", "实时监控"],
            "history_curve": ["历史曲线", "趋势图", "历史数据"],
            "alarm": ["报警", "告警", "警报", "alarm"],
            "data_export": ["导出", "导出数据", "数据导出", "excel"],
            "report": ["报表", "报告", "报告生成"],
            "user_management": ["用户管理", "权限", "登录"],
            "configuration": ["配置", "设置", "参数设置"],
        }

        logger.info(f"RequirementExtractor 初始化 (use_llm={use_llm})")

    async def _get_provider(self) -> ProviderRouter | None:
        """获取 Provider（延迟初始化）。"""
        if self._provider is None and self.use_llm:
            try:
                self._provider = ProviderRouter()
            except Exception as e:
                logger.warning(f"无法初始化 Provider: {e}，将使用规则匹配")
                self.use_llm = False
        return self._provider

    async def extract(self, requirement: str) -> ExtractedRequirements:
        """从自然语言中提取需求。

        Args:
            requirement: 用户输入的自然语言需求

        Returns:
            结构化需求
        """
        logger.info(f"开始提取需求: {requirement[:100]}")

        # 1. 基础信息提取
        result = ExtractedRequirements(raw_requirement=requirement)

        # 2. 规则匹配提取
        self._extract_by_rules(requirement, result)

        # 3. LLM 增强提取
        if self.use_llm:
            try:
                await self._extract_by_llm(requirement, result)
            except Exception as e:
                logger.warning(f"LLM 提取失败: {e}，使用规则匹配结果")

        # 4. 模板匹配
        self._match_template(result)

        logger.info(f"需求提取完成: 类型={result.project_type}, 功能={result.functionalities}")
        return result

    def _extract_by_rules(self, requirement: str, result: ExtractedRequirements) -> None:
        """使用规则匹配提取需求。"""
        req_lower = requirement.lower()

        # 提取协议
        for protocol, keywords in self._protocol_keywords.items():
            if any(kw in req_lower for kw in keywords):
                if protocol not in result.protocols:
                    result.protocols.append(protocol)

        # 提取技术栈
        for tech, keywords in self._tech_keywords.items():
            if any(kw in req_lower for kw in keywords):
                if tech not in result.tech_stack:
                    result.tech_stack.append(tech)

        # 提取功能
        for func, keywords in self._functionality_keywords.items():
            if any(kw in req_lower for kw in keywords):
                if func not in result.functionalities:
                    result.functionalities.append(func)

        # 提取关键词（简单的词频统计）
        words = re.findall(r'[一-龥]+|[a-zA-Z_]+', requirement)
        keywords = [w for w in words if len(w) > 1 and w not in ['开发', '一个', '支持', '添加']]
        result.keywords = list(set(keywords))[:10]

    async def _extract_by_llm(self, requirement: str, result: ExtractedRequirements) -> None:
        """使用 LLM 提取需求（增强准确率）。"""
        provider = await self._get_provider()
        if not provider:
            return

        prompt = f"""分析以下软件开发需求，提取结构化信息。

需求：{requirement}

请以 JSON 格式返回以下字段：
{{
    "project_type": "项目类型（如：calculator, monitor, tool, editor）",
    "project_type_confidence": 置信度（0.0-1.0）,
    "functionalities": ["功能特性列表"],
    "protocols": ["通信协议列表"],
    "tech_stack": ["技术栈列表"],
    "constraints": ["约束条件列表"],
    "keywords": ["关键词列表"]
}}

只需返回 JSON，不要其他解释。"""

        try:
            messages = [ChatMessage(role=Role.USER, content=prompt)]
            response = await provider.chat(messages, response_format="json")

            # 尝试解析 JSON
            content = response.content.strip()

            # 清理响应（移除可能的 markdown 代码块标记）
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()

            data = json.loads(content)

            # 更新结果
            if data.get("project_type"):
                result.project_type = data["project_type"]
                result.project_type_confidence = data.get("project_type_confidence", 0.0)

            if data.get("functionalities"):
                for func in data["functionalities"]:
                    if func not in result.functionalities:
                        result.functionalities.append(func)

            if data.get("protocols"):
                for proto in data["protocols"]:
                    if proto not in result.protocols:
                        result.protocols.append(proto)

            if data.get("tech_stack"):
                for tech in data["tech_stack"]:
                    if tech not in result.tech_stack:
                        result.tech_stack.append(tech)

            if data.get("constraints"):
                result.constraints = data["constraints"]

            if data.get("keywords"):
                result.keywords = data["keywords"]

            logger.info("LLM 需求提取成功")

        except Exception as e:
            logger.warning(f"LLM 提取失败: {e}")

    def _match_template(self, result: ExtractedRequirements) -> None:
        """匹配最合适的模板。"""
        if not result.keywords and not result.functionalities:
            return

        best_match = None
        best_score = 0.0

        for template in TEMPLATES:
            score = self._calculate_match_score(result, template)
            if score > best_score:
                best_score = score
                best_match = template

        if best_match and best_score > 0.3:
            result.matched_template_id = best_match.id
            result.template_match_score = best_score
            logger.info(f"匹配模板: {best_match.name} (分数: {best_score:.2f})")

    def _calculate_match_score(self, result: ExtractedRequirements, template: RequirementTemplate) -> float:
        """计算需求与模板的匹配分数。"""
        score = 0.0

        # 关键词匹配
        if result.keywords:
            template_text = f"{template.name} {template.description} {' '.join(template.tags)}"
            matches = sum(1 for kw in result.keywords if kw in template_text)
            score += matches / max(len(result.keywords), 1) * 0.3

        # 功能匹配
        if result.functionalities and template.default_variables.get("features"):
            template_features = template.default_variables["features"]
            matches = sum(1 for f in result.functionalities if f in template_features)
            score += matches / max(len(result.functionalities), 1) * 0.4

        # 标签匹配
        if result.keywords:
            tag_matches = sum(1 for tag in template.tags if tag.lower() in ' '.join(result.keywords).lower())
            score += tag_matches / max(len(template.tags), 1) * 0.3

        return min(score, 1.0)

    def get_summary(self, requirements: ExtractedRequirements) -> str:
        """生成需求摘要（用于显示）。"""
        lines = [
            "## 📋 需求分析结果\n",
            f"**项目类型**: {requirements.project_type or '未知'}",
            f"**置信度**: {requirements.project_type_confidence:.0%}\n",
        ]

        if requirements.functionalities:
            lines.append("**功能特性**:")
            for func in requirements.functionalities:
                lines.append(f"- {func}")
            lines.append("")

        if requirements.protocols:
            lines.append("**通信协议**:")
            for proto in requirements.protocols:
                lines.append(f"- {proto}")
            lines.append("")

        if requirements.tech_stack:
            lines.append("**技术栈**:")
            for tech in requirements.tech_stack:
                lines.append(f"- {tech}")
            lines.append("")

        if requirements.matched_template_id:
            lines.append(f"**匹配模板**: {requirements.matched_template_id}")
            lines.append(f"**匹配分数**: {requirements.template_match_score:.0%}\n")

        return "\n".join(lines)
