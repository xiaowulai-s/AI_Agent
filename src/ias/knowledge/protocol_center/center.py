"""ProtocolCenter —— 协议规格加载与解析器生成。"""

from __future__ import annotations

import logging
from pathlib import Path

import yaml

from ias.core.exceptions import GenerationError
from ias.knowledge.protocol_center.models import ProtocolSpec
from ias.knowledge.protocol_center.parser_gen import ParserGenerator

logger = logging.getLogger(__name__)


class ProtocolCenter:
    def __init__(self, specs_dir: str | Path) -> None:
        self._dir = Path(specs_dir)
        self._gen = ParserGenerator()

    def load(self, name: str) -> ProtocolSpec:
        spec_path = self._dir / f"{name}.yaml"
        if not spec_path.exists():
            raise GenerationError(f"Protocol spec not found: {name}")
        data = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
        return ProtocolSpec.model_validate(data)

    def list_protocols(self) -> list[str]:
        if not self._dir.exists():
            return []
        return [f.stem for f in self._dir.glob("*.yaml")]

    def generate_parser(self, name: str) -> str:
        """生成指定协议的 parser.py 源码。"""
        spec = self.load(name)
        return self._gen.generate(spec)
