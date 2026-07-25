"""需求提取器测试。"""

from __future__ import annotations

import pytest

from ias.knowledge.requirement_extractor import (
    ExtractedRequirements,
    RequirementExtractor,
)


@pytest.fixture
def extractor() -> RequirementExtractor:
    """创建需求提取器。"""
    return RequirementExtractor(use_llm=False)


class TestRequirementExtractor:
    """需求提取器测试。"""

    @pytest.mark.asyncio
    async def test_extract_modbus_sf6(self, extractor: RequirementExtractor):
        """测试提取 Modbus SF6 监测需求。"""
        req = await extractor.extract("开发一个支持 Modbus TCP 的 SF6 在线监测软件")

        # 规则匹配应该提取到协议
        assert "modbus" in req.protocols
        # 应该有功能关键词
        assert len(req.keywords) > 0
        # 应该匹配到模板
        assert req.matched_template_id is not None

    @pytest.mark.asyncio
    async def test_extract_calculator(self, extractor: RequirementExtractor):
        """测试提取计算器需求。"""
        req = await extractor.extract("开发一个支持科学计算的计算器")

        # 规则匹配提取关键词
        assert len(req.keywords) > 0
        # 模板匹配可能成功也可能失败，取决于关键词匹配分数

    @pytest.mark.asyncio
    async def test_extract_text_editor(self, extractor: RequirementExtractor):
        """测试提取文本编辑器需求。"""
        req = await extractor.extract("开发一个文本编辑器，支持语法高亮和查找替换")

        # 规则匹配提取关键词
        assert len(req.keywords) > 0

    @pytest.mark.asyncio
    async def test_extract_mqtt_monitor(self, extractor: RequirementExtractor):
        """测试提取 MQTT 监控需求。"""
        req = await extractor.extract("开发一个 MQTT 消息监控工具")

        assert "mqtt" in req.protocols

    @pytest.mark.asyncio
    async def test_extract_empty_requirement(self, extractor: RequirementExtractor):
        """测试提取空需求。"""
        req = await extractor.extract("")

        assert req.raw_requirement == ""
        assert len(req.functionalities) == 0
        assert len(req.protocols) == 0

    @pytest.mark.asyncio
    async def test_extract_short_requirement(self, extractor: RequirementExtractor):
        """测试提取短需求。"""
        req = await extractor.extract("计算器")

        assert req.raw_requirement == "计算器"
        assert len(req.keywords) > 0

    def test_extract_protocols(self, extractor: RequirementExtractor):
        """测试协议提取。"""
        test_cases = [
            ("Modbus TCP", ["modbus"]),
            ("MQTT", ["mqtt"]),
            ("IEC 61850", ["iec61850"]),
            ("串口通信", ["serial"]),
        ]

        import asyncio
        for text, expected_protocols in test_cases:
            req = asyncio.run(extractor.extract(text))
            for proto in expected_protocols:
                assert proto in req.protocols, f"Failed for: {text}"

    def test_extract_tech_stack(self, extractor: RequirementExtractor):
        """测试技术栈提取。"""
        test_cases = [
            ("开发一个带 GUI 的应用", ["pyside6"]),
            ("需要数据分析功能", ["pandas"]),
            ("显示实时曲线", ["pyqtgraph"]),
        ]

        import asyncio
        for text, expected_tech in test_cases:
            req = asyncio.run(extractor.extract(text))
            for tech in expected_tech:
                assert tech in req.tech_stack, f"Failed for: {text}"

    def test_extract_functionalities(self, extractor: RequirementExtractor):
        """测试功能提取。"""
        test_cases = [
            ("支持实时数据显示", ["realtime_display"]),
            ("需要历史曲线", ["history_curve"]),
            ("添加报警功能", ["alarm"]),
            ("支持数据导出", ["data_export"]),
        ]

        import asyncio
        for text, expected_funcs in test_cases:
            req = asyncio.run(extractor.extract(text))
            for func in expected_funcs:
                assert func in req.functionalities, f"Failed for: {text}"

    def test_get_summary(self, extractor: RequirementExtractor):
        """测试生成摘要。"""
        req = ExtractedRequirements(
            project_type="monitor",
            project_type_confidence=0.85,
            functionalities=["realtime_display", "alarm"],
            protocols=["modbus"],
            keywords=["SF6", "监测"],
            matched_template_id="sf6_monitor",
            template_match_score=0.75,
        )

        summary = extractor.get_summary(req)

        assert "项目类型" in summary
        assert "monitor" in summary
        assert "功能特性" in summary
        assert "通信协议" in summary

    @pytest.mark.asyncio
    async def test_template_matching(self, extractor: RequirementExtractor):
        """测试模板匹配。"""
        req = await extractor.extract("SF6 监测系统")

        assert req.matched_template_id in ["sf6_monitor", "partial_discharge", "micro_water_monitor"]

    @pytest.mark.asyncio
    async def test_to_dict_conversion(self, extractor: RequirementExtractor):
        """测试字典转换。"""
        req = await extractor.extract("计算器")
        data = req.to_dict()

        assert "project_type" in data
        assert "functionalities" in data
        assert "protocols" in data
        assert isinstance(data["functionalities"], list)

    @pytest.mark.asyncio
    async def test_to_json_conversion(self, extractor: RequirementExtractor):
        """测试 JSON 转换。"""
        req = await extractor.extract("计算器")
        json_str = req.to_json()

        assert json_str.startswith("{")
        assert json_str.endswith("}")
        assert "project_type" in json_str


class TestRequirementExtractorIntegration:
    """集成测试。"""

    @pytest.mark.asyncio
    async def test_complex_requirement(self):
        """测试复杂需求提取。"""
        extractor = RequirementExtractor(use_llm=False)
        req = await extractor.extract(
            "开发一个支持 Modbus TCP 和 MQTT 的 SF6 在线监测系统，"
            "需要实时显示、历史曲线、报警管理和数据导出功能"
        )

        # 验证提取结果
        assert "modbus" in req.protocols
        assert "mqtt" in req.protocols
        assert len(req.functionalities) >= 3
        assert req.project_type in ["monitor", "tool", None]

    @pytest.mark.asyncio
    async def test_minimal_requirement(self):
        """测试最小需求。"""
        extractor = RequirementExtractor(use_llm=False)
        req = await extractor.extract("一个工具")

        assert req.raw_requirement == "一个工具"
        # 即使很简单，也应该有一些提取结果
        assert req.keywords is not None
