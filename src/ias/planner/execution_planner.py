"""执行计划器 - 制定详细的执行步骤和检查点。

核心能力：
1. 制定执行步骤
2. 设置检查点
3. 中间结果验证
4. 错误恢复策略
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class ExecutionStep:
    """执行步骤。"""

    step_number: int
    description: str
    task_id: str
    expected_output: str
    validation_criteria: list[str] = field(default_factory=list)
    rollback_strategy: str = "none"

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "step_number": self.step_number,
            "description": self.description,
            "task_id": self.task_id,
            "expected_output": self.expected_output,
            "validation_criteria": self.validation_criteria,
            "rollback_strategy": self.rollback_strategy,
        }


@dataclass
class Checkpoint:
    """检查点。"""

    checkpoint_id: str
    step_number: int
    description: str
    validation_func: str = ""  # 验证函数名
    rollback_steps: list[int] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "checkpoint_id": self.checkpoint_id,
            "step_number": self.step_number,
            "description": self.description,
            "validation_func": self.validation_func,
            "rollback_steps": self.rollback_steps,
        }


@dataclass
class ExecutionPlan:
    """执行计划。"""

    plan_id: str
    requirement: str
    steps: list[ExecutionStep]
    checkpoints: list[Checkpoint] = field(default_factory=list)
    estimated_duration: str = "unknown"
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "plan_id": self.plan_id,
            "requirement": self.requirement,
            "steps": [s.to_dict() for s in self.steps],
            "checkpoints": [c.to_dict() for c in self.checkpoints],
            "estimated_duration": self.estimated_duration,
            "created_at": self.created_at.isoformat(),
        }


class ExecutionPlanner:
    """执行计划器。

    根据任务分解结果制定详细的执行计划。

    使用方式：
        planner = ExecutionPlanner()
        plan = planner.create_plan(decomposition)
    """

    def __init__(self):
        """初始化计划器。"""
        logger.info("ExecutionPlanner 初始化")

    def create_plan(self, decomposition: TaskDecomposition) -> ExecutionPlan:
        """创建执行计划。

        Args:
            decomposition: 任务分解结果

        Returns:
            执行计划
        """
        import uuid

        plan_id = str(uuid.uuid4())[:8]
        logger.info(f"创建执行计划 {plan_id}: {decomposition.original_requirement[:50]}")

        steps = []
        checkpoints = []
        step_number = 0

        # 为每个子任务创建执行步骤
        for task in decomposition.subtasks:
            step_number += 1

            # 创建步骤
            step = self._create_step(step_number, task)
            steps.append(step)

            # 创建检查点（关键步骤后）
            if task.task_type in ["generation", "modification", "testing"]:
                checkpoint = self._create_checkpoint(step_number, task)
                checkpoints.append(checkpoint)

        # 估算总时长
        total_steps = len(steps)
        estimated = self._estimate_duration(decomposition)

        plan = ExecutionPlan(
            plan_id=plan_id,
            requirement=decomposition.original_requirement,
            steps=steps,
            checkpoints=checkpoints,
            estimated_duration=estimated,
        )

        logger.info(f"执行计划创建完成: {total_steps}步骤, {len(checkpoints)}检查点")
        return plan

    def _create_step(self, step_number: int, task: SubTask) -> ExecutionStep:
        """创建执行步骤。

        Args:
            step_number: 步骤编号
            task: 子任务

        Returns:
            执行步骤
        """
        # 根据任务类型确定验证标准
        validation_criteria = self._get_validation_criteria(task.task_type)

        # 确定回滚策略
        rollback = self._get_rollback_strategy(task.task_type)

        description = task.description
        if task.dependencies:
            deps = ", ".join(task.dependencies)
            description += f" (依赖: {deps})"

        return ExecutionStep(
            step_number=step_number,
            description=description,
            task_id=task.id,
            expected_output=f"完成{task.task_type}任务",
            validation_criteria=validation_criteria,
            rollback_strategy=rollback,
        )

    def _create_checkpoint(self, step_number: int, task: SubTask) -> Checkpoint:
        """创建检查点。

        Args:
            step_number: 步骤编号
            task: 子任务

        Returns:
            检查点
        """
        checkpoint_id = f"checkpoint_{step_number}"

        # 回滚到上一步
        rollback_steps = [step_number - 1] if step_number > 1 else []

        validation_func = f"validate_{task.task_type}"

        return Checkpoint(
            checkpoint_id=checkpoint_id,
            step_number=step_number,
            description=f"验证步骤{step_number}: {task.description}",
            validation_func=validation_func,
            rollback_steps=rollback_steps,
        )

    def _get_validation_criteria(self, task_type: str) -> list[str]:
        """获取验证标准。

        Args:
            task_type: 任务类型

        Returns:
            验证标准列表
        """
        criteria_map = {
            "analysis": [
                "需求文档完整",
                "架构设计清晰",
                "技术选型合理",
            ],
            "generation": [
                "代码无语法错误",
                "功能完整",
                "符合需求",
            ],
            "modification": [
                "修改正确应用",
                "原有功能未破坏",
                "新功能正常工作",
            ],
            "testing": [
                "测试全部通过",
                "覆盖率达标",
                "无严重Bug",
            ],
        }
        return criteria_map.get(task_type, ["任务完成"])

    def _get_rollback_strategy(self, task_type: str) -> str:
        """获取回滚策略。

        Args:
            task_type: 任务类型

        Returns:
            回滚策略描述
        """
        strategy_map = {
            "analysis": "none",  # 分析阶段无需回滚
            "generation": "delete_generated_files",  # 删除生成的文件
            "modification": "restore_backup",  # 恢复备份
            "testing": "none",  # 测试失败需修复，不自动回滚
        }
        return strategy_map.get(task_type, "none")

    def _estimate_duration(self, decomposition: TaskDecomposition) -> str:
        """估算总执行时间。

        Args:
            decomposition: 任务分解

        Returns:
            时间估算描述
        """
        task_count = len(decomposition.subtasks)

        effort_map = {
            "small": 2,
            "medium": 10,
            "large": 25,
        }

        total_minutes = 0
        for task in decomposition.subtasks:
            total_minutes += effort_map.get(task.estimated_effort, 10)

        if total_minutes < 15:
            return f"约 {total_minutes} 分钟"
        elif total_minutes < 60:
            return f"约 {total_minutes // 5 * 5} 分钟"
        else:
            hours = total_minutes / 60
            return f"约 {hours:.1f} 小时"
