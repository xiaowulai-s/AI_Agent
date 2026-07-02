"""TemplateManifest / VarSpec —— 工程模板清单数据模型。"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class VarSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    default: str = ""
    description: str = ""
    required: bool = True


class TemplateManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    version: str = "1.0"
    description: str = ""
    variables: list[VarSpec] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    files: list[str] = Field(default_factory=list)
    skeleton_dirs: list[str] = Field(default_factory=list)
