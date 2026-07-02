"""PromptManager —— 模板加载、版本管理、变量替换。

模板以 YAML 形式存放于 prompts/templates/，字段: id/version/description/required_vars/template。
渲染基于 Jinja2；缺变量抛 PromptError，绝不让残缺 prompt 发到 LLM。
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml
from jinja2 import BaseLoader, Environment

from ias.core.exceptions import PromptError
from ias.prompts.models import PromptTemplate

logger = logging.getLogger(__name__)


class PromptManager:
    def __init__(self, templates_dir: str | Path) -> None:
        self.dir = Path(templates_dir)
        self._templates: dict[str, dict[str, PromptTemplate]] = {}
        self._jinja = Environment(loader=BaseLoader(), autoescape=False, keep_trailing_newline=True)
        self.load()

    def load(self) -> None:
        if not self.dir.exists():
            logger.warning("Prompt templates dir not found: %s", self.dir)
            return
        for yml in self.dir.glob("*.yaml"):
            with open(yml, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            if not data:
                continue
            tpl = PromptTemplate.model_validate(data)
            self._templates.setdefault(tpl.id, {})[tpl.version] = tpl
        logger.info("Loaded %d prompt templates", len(self._templates))

    def get(self, template_id: str, version: str = "latest") -> PromptTemplate:
        versions = self._templates.get(template_id)
        if not versions:
            raise PromptError(f"Prompt template not found: {template_id}")
        if version == "latest":
            return versions[sorted(versions.keys())[-1]]
        if version not in versions:
            raise PromptError(f"Prompt version not found: {template_id}@{version}")
        return versions[version]

    def render(self, template_id: str, variables: dict[str, Any], version: str = "latest") -> str:
        tpl = self.get(template_id, version)
        missing = set(tpl.required_vars) - set(variables.keys())
        if missing:
            raise PromptError(f"Missing prompt vars for {template_id}: {missing}")
        return self._jinja.from_string(tpl.template).render(**variables)

    def register(self, template: PromptTemplate) -> None:
        self._templates.setdefault(template.id, {})[template.version] = template

    def list_ids(self) -> list[str]:
        return list(self._templates.keys())
