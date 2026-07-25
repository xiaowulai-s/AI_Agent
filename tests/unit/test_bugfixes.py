"""Bug 修复验证测试。

验证以下修复：
1. GUI Regex 优化（移除重复 import）
2. 输入验证增强（长度限制、危险字符过滤）
3. Jinja2 变量白名单验证
"""

from __future__ import annotations

import os

# 必须在导入 PySide6 之前设置
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from ias.interface.gui_chat import ChatPanel
from ias.knowledge.template_security import (
    VariableValidator,
    validate_template_variables,
    ALLOWED_VARIABLES,
)


@pytest.fixture(scope="module")
def qapp():
    """单例 QApplication，整个模块共享。"""
    app = QApplication.instance() or QApplication([])
    yield app
    app.processEvents()


class TestGuiInputValidation:
    """GUI 输入验证测试。"""

    def test_empty_message_rejected(self, qapp):
        """测试空消息被拒绝。"""
        panel = ChatPanel()
        panel.input_edit.setPlainText("   ")
        panel._on_send()

        # 验证消息未被发送
        assert len(panel._conversation_history) == 0

    def test_long_message_truncated(self, qapp):
        """测试超长消息被截断。"""
        panel = ChatPanel()

        # 创建一个 10001 字符的消息
        long_msg = "a" * 10001
        panel.input_edit.setPlainText(long_msg)
        panel._on_send()

        # 验证消息被截断到 10000 字符
        assert len(panel._conversation_history) == 1
        assert len(panel._conversation_history[0]["content"]) == 10000

    def test_dangerous_chars_filtered(self, qapp):
        """测试危险字符被过滤。"""
        panel = ChatPanel()

        # 包含危险字符的消息
        dangerous_msg = "test\x00msg\x1a\x1b"
        panel.input_edit.setPlainText(dangerous_msg)
        panel._on_send()

        # 验证危险字符被移除
        assert len(panel._conversation_history) == 1
        content = panel._conversation_history[0]["content"]
        assert "\x00" not in content
        assert "\x1a" not in content
        assert "\x1b" not in content


class TestJinja2VariableWhitelist:
    """Jinja2 变量白名单测试。"""

    def test_allowed_variables_present(self):
        """测试白名单包含必要变量。"""
        required_vars = {
            "project_name",
            "app_title",
            "template",
            "use_modbus",
            "window_width",
            "window_height",
        }
        assert required_vars.issubset(ALLOWED_VARIABLES)

    def test_validator_accepts_whitelisted_vars(self):
        """测试验证器接受白名单变量。"""
        validator = VariableValidator()
        variables = {
            "project_name": "test",
            "app_title": "Test App",
            "template": "pyside6_basic",
        }
        is_valid, invalid = validator.validate(variables)
        assert is_valid is True
        assert len(invalid) == 0

    def test_validator_rejects_non_whitelisted_vars(self):
        """测试验证器拒绝非白名单变量。"""
        validator = VariableValidator()
        variables = {
            "project_name": "test",
            "malicious_var": "injection",
            "hack_var": "exploit",
        }
        is_valid, invalid = validator.validate(variables)
        assert is_valid is False
        assert "malicious_var" in invalid
        assert "hack_var" in invalid

    def test_validator_filters_non_whitelisted(self):
        """测试验证器过滤非白名单变量。"""
        validator = VariableValidator()
        variables = {
            "project_name": "test",
            "malicious_var": "injection",
            "app_title": "Test",
        }
        filtered = validator.filter(variables)
        assert "project_name" in filtered
        assert "app_title" in filtered
        assert "malicious_var" not in filtered

    def test_strict_mode_raises_on_invalid(self):
        """测试严格模式抛出异常。"""
        validator = VariableValidator()
        variables = {"project_name": "test", "evil": "bad"}

        with pytest.raises(ValueError, match="非法变量"):
            validator.sanitize(variables, strict=True)

    def test_lenient_mode_filters_invalid(self):
        """测试非严格模式过滤非法变量。"""
        validator = VariableValidator()
        variables = {"project_name": "test", "evil": "bad"}
        sanitized = validator.sanitize(variables, strict=False)
        assert "project_name" in sanitized
        assert "evil" not in sanitized

    def test_convenience_function_strict(self):
        """测试便捷函数（严格模式）。"""
        with pytest.raises(ValueError, match="非法变量"):
            validate_template_variables({"evil": "bad"}, strict=True)

    def test_convenience_function_lenient(self):
        """测试便捷函数（非严格模式）。"""
        result = validate_template_variables({"project_name": "test", "evil": "bad"}, strict=False)
        assert "project_name" in result
        assert "evil" not in result

    def test_add_custom_allowed_variable(self):
        """测试添加自定义允许变量。"""
        from ias.knowledge.template_security import add_allowed_variable, reset_validator

        # 添加自定义变量
        add_allowed_variable("custom_var")

        # 验证可以添加
        assert "custom_var" in ALLOWED_VARIABLES

        # 验证可以使用
        validator = VariableValidator()
        variables = {"custom_var": "test"}
        is_valid, _ = validator.validate(variables)
        assert is_valid is True

        # 清理
        reset_validator()

    def test_empty_variables_valid(self):
        """测试空变量字典是合法的。"""
        validator = VariableValidator()
        is_valid, invalid = validator.validate({})
        assert is_valid is True
        assert len(invalid) == 0
