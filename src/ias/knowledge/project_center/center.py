"""ProjectTemplateCenter —— 模板加载与渲染。

模板结构：templates/<name>/manifest.yaml + skeleton/ + files/*.j2
渲染基于 Jinja2，缺必填变量抛 GenerationError。
"""

from __future__ import annotations

import logging
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

from ias.core.exceptions import GenerationError
from ias.knowledge.project_center.manifest import TemplateManifest

logger = logging.getLogger(__name__)


class ProjectTemplateCenter:
    def __init__(self, templates_dir: str | Path) -> None:
        self._dir = Path(templates_dir)

    def load(self, name: str) -> TemplateManifest:
        manifest_path = self._dir / name / "manifest.yaml"
        if not manifest_path.exists():
            raise GenerationError(f"Template not found: {name}")
        data = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        return TemplateManifest.model_validate(data)

    def list_templates(self) -> list[str]:
        if not self._dir.exists():
            return []
        return [
            d.name
            for d in self._dir.iterdir()
            if d.is_dir() and (d / "manifest.yaml").exists()
        ]

    def render(self, name: str, variables: dict[str, str]) -> dict[str, str]:
        """渲染模板所有文件，返回 {输出路径: 内容}。"""
        manifest = self.load(name)
        files_dir = self._dir / name / "files"

        # 填充默认值 & 校验必填
        merged: dict[str, str] = {}
        for var in manifest.variables:
            val = variables.get(var.name, var.default)
            if var.required and not val:
                raise GenerationError(f"Missing required variable: {var.name}")
            merged[var.name] = val

        jinja = Environment(
            loader=FileSystemLoader(str(files_dir)),
            autoescape=False,
            keep_trailing_newline=True,
            undefined=StrictUndefined,
        )

        result: dict[str, str] = {}
        for rel_path in manifest.files:
            output_path = rel_path.removesuffix(".j2")
            template = jinja.get_template(rel_path)
            result[output_path] = template.render(**merged)
        return result

    def get_skeleton_dirs(self, name: str) -> list[str]:
        return self.load(name).skeleton_dirs
