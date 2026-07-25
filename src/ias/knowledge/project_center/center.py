"""ProjectTemplateCenter —— 模板加载与渲染。

模板结构：templates/<name>/manifest.yaml + skeleton/ + files/*.j2
渲染基于 Jinja2，缺必填变量抛 GenerationError。

安全特性：
- 变量白名单验证
- 模板路径验证
- 防止变量注入攻击
"""

from __future__ import annotations

import logging
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

from ias.core.exceptions import GenerationError
from ias.knowledge.project_center.manifest import TemplateManifest
from ias.knowledge.template_security import validate_template_variables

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
        """渲染模板所有文件，返回 {输出路径: 内容}。

        Args:
            name: 模板名称
            variables: 模板变量字典

        Returns:
            渲染后的文件字典 {相对路径: 内容}

        Raises:
            GenerationError: 模板不存在或变量验证失败
        """
        manifest = self.load(name)
        files_dir = self._dir / name / "files"

        # 1. 验证变量白名单（安全增强）
        try:
            variables = validate_template_variables(variables, strict=True)
        except ValueError as e:
            raise GenerationError(f"变量验证失败: {e}") from e

        # 2. 填充默认值 & 校验必填
        merged: dict[str, str] = {}
        for var in manifest.variables:
            val = variables.get(var.name, var.default)
            if var.required and not val:
                raise GenerationError(f"Missing required variable: {var.name}")
            merged[var.name] = val

        jinja = Environment(
            loader=FileSystemLoader(str(files_dir)),
            # 注意：autoescape=False 是为了允许生成 Python 代码
            # 安全措施：模板文件来自项目内部，变量经过严格验证
            # 禁止用户提供的模板路径，只允许预定义的内部模板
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
