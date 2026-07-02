"""ProtocolCenter 单元测试。"""

from __future__ import annotations

from pathlib import Path

import pytest

from ias.knowledge.protocol_center.center import ProtocolCenter
from ias.knowledge.protocol_center.crc import crc16_ccitt, crc16_modbus, verify_crc

_SPECS = (
    Path(__file__).resolve().parents[2]
    / "src" / "ias" / "knowledge" / "protocol_center" / "specs"
)


@pytest.fixture
def center() -> ProtocolCenter:
    return ProtocolCenter(_SPECS)


# ---- CRC ----


def test_crc16_modbus_known_vector():
    # 标准测试向量: CRC-16/MODBUS of "123456789" = 0x4B37
    assert crc16_modbus(b"123456789") == 0x4B37


def test_crc16_modbus_modbus_frame():
    # Modbus RTU 帧: 01 03 00 00 00 0A → CRC = 0xCDC5
    data = bytes([0x01, 0x03, 0x00, 0x00, 0x00, 0x0A])
    assert crc16_modbus(data) == 0xCDC5


def test_crc16_modbus_empty():
    assert crc16_modbus(b"") == 0xFFFF


def test_verify_crc():
    data = bytes([0x01, 0x03, 0x00, 0x00, 0x00, 0x0A])
    assert verify_crc(data, 0xCDC5) is True
    assert verify_crc(data, 0x0000) is False


def test_crc16_ccitt_not_none():
    assert crc16_ccitt(b"test") > 0


# ---- ProtocolCenter ----


def test_list_protocols(center: ProtocolCenter):
    protocols = center.list_protocols()
    assert "modbus_tcp" in protocols
    assert "modbus_rtu" in protocols


def test_load_spec(center: ProtocolCenter):
    spec = center.load("modbus_tcp")
    assert spec.name == "modbus_tcp"
    assert spec.transport == "tcp"
    assert len(spec.fields) == 5
    assert spec.fields[0].name == "transaction_id"


def test_load_rtu_spec_has_crc(center: ProtocolCenter):
    spec = center.load("modbus_rtu")
    assert spec.crc_config.get("algorithm") == "modbus"


def test_generate_parser_tcp(center: ProtocolCenter):
    code = center.generate_parser("modbus_tcp")
    assert "def parse" in code
    assert "transaction_id" in code
    assert "check_crc" not in code


def test_generate_parser_rtu_has_crc(center: ProtocolCenter):
    code = center.generate_parser("modbus_rtu")
    assert "def parse" in code
    assert "check_crc" in code
    assert "crc16_modbus" in code


def test_generate_parser_importable(center: ProtocolCenter):
    """生成的 parser 应可被 exec 导入。"""
    code = center.generate_parser("modbus_tcp")
    ns: dict = {}
    exec(code, ns)
    assert "parse" in ns
    frame = bytes([0x00, 0x01, 0x00, 0x00, 0x00, 0x06, 0x01, 0x03])
    result = ns["parse"](frame)
    assert result["transaction_id"] == 1
    assert result["function_code"] == 3
