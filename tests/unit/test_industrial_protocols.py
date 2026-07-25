"""工业协议支持测试。"""

from __future__ import annotations

import pytest

from ias.knowledge.protocol_center import ProtocolCenter


class TestIndustrialProtocols:
    """工业协议测试。"""

    @pytest.fixture
    def protocol_center(self):
        """创建协议中心。"""
        return ProtocolCenter("src/ias/knowledge/protocol_center/specs")

    def test_list_all_protocols(self, protocol_center):
        """测试列出所有协议。"""
        protocols = protocol_center.list_protocols()

        assert isinstance(protocols, list)
        assert "modbus_rtu" in protocols
        assert "modbus_tcp" in protocols
        assert "iec_61850" in protocols
        assert "dnp3" in protocols

    def test_load_iec_61850(self, protocol_center):
        """测试加载 IEC 61850 规范。"""
        spec = protocol_center.load("iec_61850")

        assert spec.name == "iec_61850"
        assert spec.version == "1.0"
        assert spec.transport == "tcp"
        assert "61850" in spec.description or "电力" in spec.description
        assert len(spec.fields) > 0

    def test_load_dnp3(self, protocol_center):
        """测试加载 DNP3 规范。"""
        spec = protocol_center.load("dnp3")

        assert spec.name == "dnp3"
        assert spec.version == "1.0"
        assert spec.transport == "tcp"
        assert "DNP3" in spec.description or "电力" in spec.description
        assert len(spec.fields) > 0

    def test_iec_61850_fields(self, protocol_center):
        """测试 IEC 61850 字段定义。"""
        spec = protocol_center.load("iec_61850")

        field_names = [f.name for f in spec.fields]
        assert "apci_tag" in field_names or "apdu" in field_names

    def test_dnp3_fields(self, protocol_center):
        """测试 DNP3 字段定义。"""
        spec = protocol_center.load("dnp3")

        field_names = [f.name for f in spec.fields]
        # DNP3 应有标准字段
        expected_fields = ["start_bytes", "length", "control", "destination", "source"]
        assert any(f in field_names for f in expected_fields)

    def test_dnp3_crc_config(self, protocol_center):
        """测试 DNP3 CRC 配置。"""
        spec = protocol_center.load("dnp3")

        assert spec.crc_config is not None
        assert "algorithm" in spec.crc_config or "polynomial" in spec.crc_config

    def test_generate_iec_61850_parser(self, protocol_center):
        """测试生成 IEC 61850 解析器。"""
        parser_code = protocol_center.generate_parser("iec_61850")

        assert isinstance(parser_code, str)
        assert "def parse(" in parser_code
        assert "result" in parser_code

    def test_generate_dnp3_parser(self, protocol_center):
        """测试生成 DNP3 解析器。"""
        parser_code = protocol_center.generate_parser("dnp3")

        assert isinstance(parser_code, str)
        assert "def parse(" in parser_code

    def test_parse_iec_61850_frame(self, protocol_center):
        """测试解析 IEC 61850 帧。"""
        # 创建一个模拟的 IEC 61850 帧（最小帧）
        frame = bytes([0x00, 0x01, 0x02] + [0x00] * 10)

        parser_code = protocol_center.generate_parser("iec_61850")
        # 动态执行生成的解析器
        exec_globals = {}
        exec(parser_code, exec_globals)

        parse_func = exec_globals["parse"]
        result = parse_func(frame)

        assert isinstance(result, dict)
        assert "apci_tag" in result or "apdu" in result

    def test_parse_dnp3_frame(self, protocol_center):
        """测试解析 DNP3 帧。"""
        # 创建一个模拟的 DNP3 帧（最小帧）
        # Start bytes: 0x0564, Length: 10, Control: 0x00, Dest: 0x0001, Src: 0x0000
        frame = bytes([0x64, 0x05, 0x0A, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00] + [0x00] * 5)

        parser_code = protocol_center.generate_parser("dnp3")
        exec_globals = {}
        exec(parser_code, exec_globals)

        parse_func = exec_globals["parse"]
        result = parse_func(frame)

        assert isinstance(result, dict)

    def test_modbus_protocols_still_work(self, protocol_center):
        """测试 Modbus 协议仍然正常工作。"""
        modbus_rtu = protocol_center.load("modbus_rtu")
        assert modbus_rtu.name == "modbus_rtu"

        modbus_tcp = protocol_center.load("modbus_tcp")
        assert modbus_tcp.name == "modbus_tcp"

        parser_code = protocol_center.generate_parser("modbus_tcp")
        assert "def parse(" in parser_code

    def test_protocol_not_found(self, protocol_center):
        """测试加载不存在的协议。"""
        from ias.core.exceptions import GenerationError

        with pytest.raises(GenerationError, match="Protocol spec not found"):
            protocol_center.load("nonexistent_protocol")
