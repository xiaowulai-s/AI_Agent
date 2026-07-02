"""IAS 异常体系。

所有自定义异常继承 IASException，便于上层统一捕获与日志记录。
"""

from __future__ import annotations


class IASException(Exception):
    """所有 IAS 异常的基类。"""


class IllegalStateTransition(IASException):
    """Agent 状态机非法迁移。"""


class ConfigError(IASException):
    """配置加载或校验失败。"""


class ProviderError(IASException):
    """LLM Provider 调用失败（超时、限流、鉴权错误等）。"""


class ProviderUnavailable(ProviderError):
    """Provider 不可用，触发 Router 降级到下一个 Provider。"""


class ToolError(IASException):
    """工具执行或鉴权失败。"""


class ToolForbidden(ToolError):
    """Agent 无权限调用该工具。"""


class PromptError(IASException):
    """Prompt 模板渲染失败（缺变量、模板不存在等）。"""


class PlannerError(IASException):
    """规划器解析 LLM 输出失败或任务树非法。"""


class WorkflowError(IASException):
    """工作流错误（DAG 环检测、节点未找到等）。"""


class CircularDependency(WorkflowError):
    """DAG 存在环。"""


class CheckpointError(IASException):
    """断点恢复失败。"""


class GenerationError(IASException):
    """项目生成失败（模板渲染、落盘等）。"""
