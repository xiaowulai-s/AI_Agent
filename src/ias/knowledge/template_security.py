"""Jinja2 模板安全增强模块。

提供变量白名单验证、模板安全配置等功能。
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


# 全局允许的变量白名单（可根据需要扩展）
ALLOWED_VARIABLES: set[str] = {
    # 基础项目信息
    "project_name",
    "app_title",
    "app_description",
    "author",
    "version",
    # 模板选择
    "template",
    "template_name",
    # 功能特性
    "use_modbus",
    "use_database",
    "use_logging",
    "use_config",
    # UI 相关
    "window_width",
    "window_height",
    "window_title",
    "theme",
    # 协议相关
    "protocol_name",
    "protocol_port",
    "protocol_slave_id",
    # 数据库相关
    "database_type",
    "database_host",
    "database_port",
    "database_name",
    # 其他
    "company",
    "year",
    "description",
    "features",
}


class VariableValidator:
    """Jinja2 变量验证器。

    确保只有白名单中的变量才能传递给模板渲染，
    防止变量注入攻击。
    """

    def __init__(self, allowed_vars: set[str] | None = None):
        """初始化验证器。

        Args:
            allowed_vars: 允许的变量集合，默认使用全局白名单
        """
        self.allowed_vars = allowed_vars or ALLOWED_VARIABLES
        logger.info(f"VariableValidator 初始化，允许 {len(self.allowed_vars)} 个变量")

    def validate(self, variables: dict[str, Any]) -> tuple[bool, list[str]]:
        """验证变量是否在白名单中。

        Args:
            variables: 待验证的变量字典

        Returns:
            (是否全部合法, 非法变量列表)
        """
        invalid_vars = [var for var in variables if var not in self.allowed_vars]

        if invalid_vars:
            logger.warning(f"发现 {len(invalid_vars)} 个非法变量: {invalid_vars}")
            return False, invalid_vars

        return True, []

    def filter(self, variables: dict[str, Any]) -> dict[str, Any]:
        """过滤变量，只保留白名单内的变量。

        Args:
            variables: 原始变量字典

        Returns:
            过滤后的变量字典
        """
        filtered = {k: v for k, v in variables.items() if k in self.allowed_vars}

        if len(filtered) != len(variables):
            removed = set(variables.keys()) - set(filtered.keys())
            logger.info(f"过滤掉了 {len(removed)} 个非白名单变量: {removed}")

        return filtered

    def sanitize(self, variables: dict[str, Any], strict: bool = True) -> dict[str, Any]:
        """清理并验证变量。

        Args:
            variables: 原始变量字典
            strict: 是否严格模式（True=拒绝非法变量，False=仅过滤）

        Returns:
            清理后的变量字典

        Raises:
            ValueError: strict=True 时发现非法变量则抛出异常
        """
        is_valid, invalid_vars = self.validate(variables)

        if not is_valid:
            if strict:
                raise ValueError(
                    f"检测到非法变量: {', '.join(invalid_vars)}. "
                    f"只允许以下变量: {', '.join(sorted(self.allowed_vars))}"
                )
            else:
                logger.warning(f"非严格模式，过滤非法变量: {invalid_vars}")
                return self.filter(variables)

        return variables


# 全局验证器实例
_global_validator: VariableValidator | None = None


def get_validator() -> VariableValidator:
    """获取全局变量验证器实例。"""
    global _global_validator
    if _global_validator is None:
        _global_validator = VariableValidator()
    return _global_validator


def validate_template_variables(variables: dict[str, Any], strict: bool = True) -> dict[str, Any]:
    """验证模板变量（便捷函数）。

    Args:
        variables: 待验证的变量字典
        strict: 是否严格模式

    Returns:
        验证后的变量字典
    """
    validator = get_validator()
    return validator.sanitize(variables, strict=strict)


def add_allowed_variable(var_name: str) -> None:
    """添加允许的变量到全局白名单。

    Args:
        var_name: 变量名
    """
    ALLOWED_VARIABLES.add(var_name)
    logger.info(f"添加白名单变量: {var_name}")


def reset_validator() -> None:
    """重置全局验证器。"""
    global _global_validator
    _global_validator = None
