"""Knowledge Bundle —— 聚合项目模板中心与协议知识中心。"""

from __future__ import annotations

from dataclasses import dataclass

from ias.knowledge.project_center.center import ProjectTemplateCenter
from ias.knowledge.protocol_center.center import ProtocolCenter


@dataclass
class KnowledgeBundle:
    templates: ProjectTemplateCenter
    protocols: ProtocolCenter
