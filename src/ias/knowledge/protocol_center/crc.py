"""CRC 校验库 —— Modbus CRC-16 (多项式 0xA001) 与 CCITT。"""

from __future__ import annotations


def crc16_modbus(data: bytes) -> int:
    """Modbus CRC-16，多项式 0xA001，初始值 0xFFFF。"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc


def crc16_ccitt(data: bytes) -> int:
    """CRC-CCITT，多项式 0x1021，初始值 0xFFFF。"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF
    return crc


def verify_crc(data: bytes, expected: int) -> bool:
    """校验 Modbus CRC-16。"""
    return crc16_modbus(data) == expected
