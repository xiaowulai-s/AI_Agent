"""ParserGenerator —— 从 ProtocolSpec 生成 parser.py 源码。

基于 Jinja2 模板渲染，生成的 parser 含 parse() 函数与可选 CRC 校验。
"""

from __future__ import annotations

from jinja2 import Environment

from ias.knowledge.protocol_center.models import ProtocolSpec

_PARSER_TEMPLATE = '''"""{{ spec.name }} 协议解析器 —— 由 IAS ProtocolCenter 自动生成。"""


def parse(frame: bytes) -> dict:
    """解析 {{ spec.name }} 帧，返回字段字典。"""
    result = {}
{% for field in spec.fields %}
    result["{{ field.name }}"] = int.from_bytes(
        frame[{{ field.offset }}:{{ field.offset + field.length }}],
        "{{ field.byte_order }}",
    )
{% endfor %}
    return result

{% if has_crc %}
from ias.knowledge.protocol_center.crc import crc16_modbus


def check_crc(frame: bytes) -> bool:
    """校验 CRC16-Modbus：数据部分 + 2 字节 CRC（小端序）。"""
    data = frame[:-2]
    expected = int.from_bytes(frame[-2:], "little")
    return crc16_modbus(data) == expected
{% endif %}
'''


class ParserGenerator:
    def __init__(self) -> None:
        self._jinja = Environment(autoescape=False, keep_trailing_newline=True)

    def generate(self, spec: ProtocolSpec) -> str:
        """生成 parser.py 源码字符串。"""
        has_crc = bool(spec.crc_config and spec.crc_config.get("algorithm") == "modbus")
        template = self._jinja.from_string(_PARSER_TEMPLATE)
        return template.render(spec=spec, has_crc=has_crc)
