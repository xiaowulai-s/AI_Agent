"""需求模板库 (Requirement Templates)

提供预定义的工业软件开发需求模板，帮助用户快速开始。

模板分类：
- 基础工具：计算器、文本编辑器等
- 工业监测：Modbus 设备、局放监测等
- 通信协议：Modbus、MQTT、IEC 61850 等
- 数据处理：数据库、报表、曲线等
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class RequirementTemplate:
    """需求模板数据结构。"""
    id: str
    name: str
    category: str
    description: str
    example: str
    tags: list[str] = field(default_factory=list)
    default_variables: dict[str, Any] = field(default_factory=dict)


# 预定义模板库
TEMPLATES: list[RequirementTemplate] = [
    # 基础工具
    RequirementTemplate(
        id="calculator",
        name="计算器",
        category="基础工具",
        description="开发一个功能完整的计算器，支持基本运算和科学计算",
        example="开发一个计算器",
        tags=["PySide6", "数学", "工具"],
        default_variables={
            "project_type": "calculator",
            "features": ["basic_math", "scientific", "history"],
        },
    ),
    RequirementTemplate(
        id="text_editor",
        name="文本编辑器",
        category="基础工具",
        description="开发一个文本编辑器，支持语法高亮、查找替换",
        example="开发一个文本编辑器",
        tags=["PySide6", "编辑器", "工具"],
        default_variables={
            "project_type": "text_editor",
            "features": ["syntax_highlight", "find_replace", "line_numbers"],
        },
    ),
    RequirementTemplate(
        id="programmer_calculator",
        name="程序员计算器",
        category="基础工具",
        description="开发一个程序员专用的计算器，支持进制转换、位运算",
        example="开发一个程序员计算器",
        tags=["PySide6", "数学", "程序员工具"],
        default_variables={
            "project_type": "calculator",
            "features": ["base_conversion", "bit_operations", "hex_view"],
        },
    ),

    # 工业监测
    RequirementTemplate(
        id="sf6_monitor",
        name="SF6 在线监测",
        category="工业监测",
        description="开发一个 SF6 气体在线监测系统，支持实时数据显示、历史曲线、报警管理",
        example="开发一个支持 Modbus TCP 的 SF6 在线监测软件",
        tags=["Modbus", "监测", "电力", "SCADA"],
        default_variables={
            "project_type": "monitor",
            "protocol": "Modbus TCP",
            "features": ["realtime_display", "history_curve", "alarm", "data_export"],
            "parameters": ["density", "temperature", "pressure", "micro_water"],
        },
    ),
    RequirementTemplate(
        id="partial_discharge",
        name="局放分析系统",
        category="工业监测",
        description="开发一个局部放电监测与诊断系统，支持 PRPD 图谱、FFT 分析",
        example="开发一个局放分析系统",
        tags=["监测", "诊断", "电力", "信号处理"],
        default_variables={
            "project_type": "partial_discharge",
            "features": ["prpd", "fft_analysis", "trend_chart", "alarm"],
        },
    ),
    RequirementTemplate(
        id="micro_water_monitor",
        name="微水监测",
        category="工业监测",
        description="开发一个微水含量监测系统，支持多点位监测和数据统计",
        example="开发一个微水监测系统",
        tags=["监测", "湿度", "电力"],
        default_variables={
            "project_type": "monitor",
            "protocol": "Modbus RTU",
            "features": ["multipoint_monitor", "statistics", "report"],
        },
    ),

    # 通信协议
    RequirementTemplate(
        id="modbus_tcp_client",
        name="Modbus TCP 客户端",
        category="通信协议",
        description="开发一个 Modbus TCP 客户端工具，支持寄存器读写、批量操作",
        example="开发一个 Modbus TCP 调试工具",
        tags=["Modbus", "TCP", "调试工具"],
        default_variables={
            "project_type": "modbus_tool",
            "protocol": "Modbus TCP",
            "features": ["register_read_write", "batch_operation", "logging"],
        },
    ),
    RequirementTemplate(
        id="modbus_rtu_master",
        name="Modbus RTU 主站",
        category="通信协议",
        description="开发一个 Modbus RTU 主站程序，支持多从站轮询",
        example="开发一个 Modbus RTU 主站",
        tags=["Modbus", "RTU", "串口"],
        default_variables={
            "project_type": "modbus_master",
            "protocol": "Modbus RTU",
            "features": ["multi_slave", "polling", "error_handling"],
        },
    ),
    RequirementTemplate(
        id="mqtt_monitor",
        name="MQTT 监控程序",
        category="通信协议",
        description="开发一个 MQTT 消息订阅和发布工具",
        example="开发一个 MQTT 监控程序",
        tags=["MQTT", "物联网", "消息"],
        default_variables={
            "project_type": "mqtt_tool",
            "features": ["subscribe", "publish", "message_history", "topic_tree"],
        },
    ),
    RequirementTemplate(
        id="iec61850_client",
        name="IEC 61850 客户端",
        category="通信协议",
        description="开发一个 IEC 61850 协议客户端",
        example="开发一个 IEC 61850 客户端",
        tags=["IEC61850", "电力", "MMS"],
        default_variables={
            "project_type": "iec61850_client",
            "features": ["browse_model", "read_data", "subscribe_report"],
        },
    ),

    # 数据处理
    RequirementTemplate(
        id="database_manager",
        name="数据库管理工具",
        category="数据处理",
        description="开发一个数据库查询和管理工具",
        example="开发一个 SQLite 数据库管理工具",
        tags=["数据库", "SQL", "管理"],
        default_variables={
            "project_type": "db_tool",
            "database": "SQLite",
            "features": ["query_editor", "table_browser", "data_import_export"],
        },
    ),
    RequirementTemplate(
        id="report_generator",
        name="报表生成器",
        category="数据处理",
        description="开发一个自动报表生成工具",
        example="开发一个自动报表生成工具",
        tags=["报表", "Excel", "PDF"],
        default_variables={
            "project_type": "report",
            "formats": ["Excel", "PDF"],
            "features": ["template_design", "auto_fill", "schedule"],
        },
    ),
    RequirementTemplate(
        id="trend_chart",
        name="趋势图组件",
        category="数据处理",
        description="开发一个实时趋势图显示组件",
        example="开发一个趋势图显示组件",
        tags=["图表", "实时", "可视化"],
        default_variables={
            "project_type": "chart",
            "chart_type": "trend",
            "features": ["realtime_update", "zoom_pan", "legend", "export"],
        },
    ),
]


class RequirementTemplateLibrary:
    """需求模板库管理器。"""

    # 允许的模板 ID 白名单（防止注入）
    ALLOWED_TEMPLATE_IDS: set[str] = {t.id for t in TEMPLATES}

    def __init__(self) -> None:
        self._templates: dict[str, RequirementTemplate] = {
            t.id: t for t in TEMPLATES
        }
        self._templates_dict: dict[str, RequirementTemplate] = dict(self._templates)  # 缓存

    def get_template(self, template_id: str) -> RequirementTemplate | None:
        """获取单个模板。

        Args:
            template_id: 模板 ID（必须在白名单中）

        Returns:
            模板对象，如果不存在返回 None
        """
        # 验证 template_id 在白名单中（防止注入）
        if template_id not in self.ALLOWED_TEMPLATE_IDS:
            logger.warning("Invalid template_id: %s", template_id)
            return None
        return self._templates_dict.get(template_id)

    def list_templates(self, category: str | None = None) -> list[RequirementTemplate]:
        """列出所有模板，可按分类筛选。"""
        templates = list(self._templates.values())
        if category:
            templates = [t for t in templates if t.category == category]
        return sorted(templates, key=lambda t: (t.category, t.name))

    def get_categories(self) -> list[str]:
        """获取所有分类。"""
        return sorted(set(t.category for t in self._templates.values()))

    def get_templates_by_category(self) -> dict[str, list[RequirementTemplate]]:
        """按分类分组返回模板。"""
        result: dict[str, list[RequirementTemplate]] = {}
        for t in self._templates.values():
            result.setdefault(t.category, []).append(t)
        return dict(sorted(result.items()))

    def search_templates(self, keyword: str) -> list[RequirementTemplate]:
        """根据关键词搜索模板。"""
        keyword_lower = keyword.lower()
        results = []
        for t in self._templates.values():
            if (
                keyword_lower in t.name.lower()
                or keyword_lower in t.description.lower()
                or keyword_lower in t.category.lower()
                or any(keyword_lower in tag.lower() for tag in t.tags)
            ):
                results.append(t)
        return results

    def get_template_example(self, template_id: str) -> str | None:
        """获取模板示例文本。"""
        template = self._templates.get(template_id)
        return template.example if template else None

    def generate_requirement_text(
        self,
        template_id: str,
        custom_params: dict[str, Any] | None = None,
    ) -> str | None:
        """基于模板生成需求文本。"""
        template = self._templates.get(template_id)
        if not template:
            return None

        # 合并默认变量和自定义参数
        variables = {**template.default_variables}
        if custom_params:
            variables.update(custom_params)

        # 生成需求文本（简单实现，后续可优化为更智能的文本生成）
        base_text = template.example
        return base_text
