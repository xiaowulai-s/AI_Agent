"""任务分解器 - 将复杂需求拆解为可执行的子任务。

核心能力：
1. 分析需求复杂度
2. 自动拆解为子任务
3. 识别任务依赖关系
4. 评估工作量
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class ComplexityLevel(Enum):
    """任务复杂度级别。"""

    SIMPLE = "simple"  # 简单：单步任务
    MEDIUM = "medium"  # 中等：多步任务
    COMPLEX = "complex"  # 复杂：需要规划


@dataclass
class SubTask:
    """子任务。"""

    id: str
    description: str
    task_type: str  # "generation", "modification", "analysis", "testing"
    dependencies: list[str] = field(default_factory=list)  # 依赖的子任务ID
    estimated_effort: str = "medium"  # "small", "medium", "large"
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "id": self.id,
            "description": self.description,
            "task_type": self.task_type,
            "dependencies": self.dependencies,
            "estimated_effort": self.estimated_effort,
            "metadata": self.metadata,
        }


@dataclass
class TaskDecomposition:
    """任务分解结果。"""

    original_requirement: str
    complexity: ComplexityLevel
    subtasks: list[SubTask]
    total_estimated_time: str = "unknown"
    reasoning: str = ""

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "original_requirement": self.original_requirement,
            "complexity": self.complexity.value,
            "subtasks": [st.to_dict() for st in self.subtasks],
            "total_estimated_time": self.total_estimated_time,
            "reasoning": self.reasoning,
        }


class TaskDecomposer:
    """任务分解器。

    分析需求并自动拆解为可执行的子任务。

    使用方式：
        decomposer = TaskDecomposer()
        result = decomposer.decompose("开发一个电商网站")
    """

    def __init__(self):
        """初始化分解器。"""
        logger.info("TaskDecomposer 初始化")

    def analyze_complexity(self, requirement: str) -> ComplexityLevel:
        """分析需求复杂度。

        Args:
            requirement: 用户需求

        Returns:
            复杂度级别
        """
        # 简单的启发式规则
        length = len(requirement)

        # 检查复杂度关键词
        complex_keywords = [
            "完整", "全套", "系统", "平台", "网站", "应用", "完整系统",
            "完整", "全套", "整个", "全部"
        ]
        medium_keywords = [
            "添加", "修改", "优化", "改进", "增强", "支持",
            "添加", "修改", "优化", "改进", "增强"
        ]

        has_complex = any(kw in requirement for kw in complex_keywords)
        has_medium = any(kw in requirement for kw in medium_keywords)

        if length > 100 or has_complex:
            return ComplexityLevel.COMPLEX
        elif length > 30 or has_medium:
            return ComplexityLevel.MEDIUM
        else:
            return ComplexityLevel.SIMPLE

    def decompose(self, requirement: str) -> TaskDecomposition:
        """拆解需求为子任务。

        Args:
            requirement: 用户需求

        Returns:
            任务分解结果
        """
        logger.info(f"开始分解任务: {requirement[:100]}")

        complexity = self.analyze_complexity(requirement)

        if complexity == ComplexityLevel.SIMPLE:
            subtasks = self._decompose_simple(requirement)
        elif complexity == ComplexityLevel.MEDIUM:
            subtasks = self._decompose_medium(requirement)
        else:
            subtasks = self._decompose_complex(requirement)

        decomposition = TaskDecomposition(
            original_requirement=requirement,
            complexity=complexity,
            subtasks=subtasks,
            reasoning=f"根据需求长度({len(requirement)}字符)和关键词分析，判定为{complexity.value}任务",
        )

        logger.info(f"任务分解完成: {complexity.value}, {len(subtasks)}个子任务")
        return decomposition

    def _decompose_simple(self, requirement: str) -> list[SubTask]:
        """分解简单任务。

        Args:
            requirement: 用户需求

        Returns:
            子任务列表
        """
        return [
            SubTask(
                id="task_1",
                description=requirement,
                task_type="generation",
                estimated_effort="small",
            )
        ]

    def _decompose_medium(self, requirement: str) -> list[SubTask]:
        """分解中等任务。

        Args:
            requirement: 用户需求

        Returns:
            子任务列表
        """
        subtasks = []

        # 分析需求类型
        if "添加" in requirement or "增加" in requirement:
            # 添加功能任务
            subtasks = [
                SubTask(
                    id="analysis_1",
                    description="分析现有代码结构",
                    task_type="analysis",
                    estimated_effort="small",
                ),
                SubTask(
                    id="gen_1",
                    description=requirement,
                    task_type="modification",
                    dependencies=["analysis_1"],
                    estimated_effort="medium",
                ),
                SubTask(
                    id="test_1",
                    description="测试新功能",
                    task_type="testing",
                    dependencies=["gen_1"],
                    estimated_effort="small",
                ),
            ]
        else:
            # 通用中等任务
            subtasks = [
                SubTask(
                    id="analysis_1",
                    description="需求分析和架构设计",
                    task_type="analysis",
                    estimated_effort="small",
                ),
                SubTask(
                    id="gen_1",
                    description=f"生成代码: {requirement}",
                    task_type="generation",
                    dependencies=["analysis_1"],
                    estimated_effort="medium",
                ),
                SubTask(
                    id="test_1",
                    description="测试验证",
                    task_type="testing",
                    dependencies=["gen_1"],
                    estimated_effort="small",
                ),
            ]

        return subtasks

    def _decompose_complex(self, requirement: str) -> list[SubTask]:
        """分解复杂任务。

        Args:
            requirement: 用户需求

        Returns:
            子任务列表
        """
        # 识别需求类型
        is_web_app = any(kw in requirement for kw in ["网站", "web", "应用", "app"])
        is_monitor = any(kw in requirement for kw in ["监测", "监控", "monitor", "监控"])
        has_database = any(kw in requirement for kw in ["数据库", "db", "sqlite", "mysql"])
        has_ui = any(kw in requirement for kw in ["界面", "gui", "ui", "界面"])

        subtasks = []

        # 1. 需求分析
        subtasks.append(
            SubTask(
                id="analysis",
                description="需求分析和架构设计",
                task_type="analysis",
                estimated_effort="medium",
                metadata={"priority": "high"},
            )
        )

        # 2. 架构设计（如果需要）
        if is_web_app or is_monitor:
            subtasks.append(
                SubTask(
                    id="architecture",
                    description="系统架构设计",
                    task_type="analysis",
                    dependencies=["analysis"],
                    estimated_effort="medium",
                    metadata={"priority": "high"},
                )
            )
            analysis_dep = ["architecture"]
        else:
            analysis_dep = ["analysis"]

        # 3. 数据库设计（如果需要）
        if has_database:
            subtasks.append(
                SubTask(
                    id="database_design",
                    description="数据库设计",
                    task_type="analysis",
                    dependencies=analysis_dep,
                    estimated_effort="small",
                )
            )
            db_dep = ["database_design"]
        else:
            db_dep = analysis_dep

        # 4. 核心模块生成
        core_task_id = "core_generation"
        subtasks.append(
            SubTask(
                id=core_task_id,
                description="生成核心代码",
                task_type="generation",
                dependencies=db_dep,
                estimated_effort="large",
                metadata={"priority": "high"},
            )
        )

        # 5. UI 生成（如果需要）
        if has_ui:
            subtasks.append(
                SubTask(
                    id="ui_generation",
                    description="生成用户界面",
                    task_type="generation",
                    dependencies=[core_task_id],
                    estimated_effort="medium",
                )
            )
            ui_dep = ["ui_generation"]
        else:
            ui_dep = [core_task_id]

        # 6. 集成
        subtasks.append(
            SubTask(
                id="integration",
                description="集成和优化",
                task_type="modification",
                dependencies=ui_dep,
                estimated_effort="medium",
            )
        )

        # 7. 测试
        subtasks.append(
            SubTask(
                id="testing",
                description="完整测试验证",
                task_type="testing",
                dependencies=["integration"],
                estimated_effort="medium",
                metadata={"priority": "high"},
            )
        )

        return subtasks

    def estimate_effort(self, task: SubTask) -> str:
        """估算子任务工作量。

        Args:
            task: 子任务

        Returns:
            工作量描述
        """
        effort_map = {
            "small": "< 5 分钟",
            "medium": "5-15 分钟",
            "large": "15-30 分钟",
        }
        return effort_map.get(task.estimated_effort, "未知")

    def identify_dependencies(self, subtasks: list[SubTask]) -> dict[str, list[str]]:
        """识别任务依赖关系。

        Args:
            subtasks: 子任务列表

        Returns:
            依赖关系字典 {task_id: [dependencies]}
        """
        deps = {}
        for task in subtasks:
            deps[task.id] = task.dependencies
        return deps
