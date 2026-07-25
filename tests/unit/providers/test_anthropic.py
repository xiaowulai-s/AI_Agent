"""Anthropic Claude Provider 测试。"""

from __future__ import annotations

import os

import pytest

from ias.providers.anthropic import AnthropicProvider, DEFAULT_MODEL


class TestAnthropicProvider:
    """Anthropic Provider 测试。"""

    def test_provider_creation(self):
        """测试 Provider 创建。"""
        provider = AnthropicProvider()

        assert provider.name == "anthropic"
        assert provider.model == DEFAULT_MODEL
        assert provider.base_url == "https://api.anthropic.com/v1"

    def test_provider_custom_config(self):
        """测试自定义配置。"""
        provider = AnthropicProvider(
            model="claude-3-opus-20240229",
            timeout=120.0,
        )

        assert provider.model == "claude-3-opus-20240229"
        assert provider._timeout == 120.0

    def test_provider_is_configured_without_key(self):
        """测试未配置 API Key。"""
        # 保存原始环境变量
        original_key = os.environ.get("ANTHROPIC_API_KEY")

        try:
            # 清除环境变量
            if "ANTHROPIC_API_KEY" in os.environ:
                del os.environ["ANTHROPIC_API_KEY"]

            provider = AnthropicProvider()
            assert not provider.is_configured()

        finally:
            # 恢复环境变量
            if original_key is not None:
                os.environ["ANTHROPIC_API_KEY"] = original_key

    def test_provider_is_configured_with_key(self):
        """测试配置了 API Key。"""
        # 保存原始环境变量
        original_key = os.environ.get("ANTHROPIC_API_KEY")

        try:
            # 设置环境变量
            os.environ["ANTHROPIC_API_KEY"] = "test_key_12345"

            provider = AnthropicProvider()
            assert provider.is_configured()

        finally:
            # 恢复环境变量
            if original_key is not None:
                os.environ["ANTHROPIC_API_KEY"] = original_key
            elif "ANTHROPIC_API_KEY" in os.environ:
                del os.environ["ANTHROPIC_API_KEY"]

    def test_provider_headers(self):
        """测试请求头。"""
        os.environ["ANTHROPIC_API_KEY"] = "test_key"

        provider = AnthropicProvider()
        headers = provider._headers()

        assert "x-api-key" in headers
        assert headers["x-api-key"] == "test_key"
        assert "anthropic-version" in headers
        assert headers["anthropic-version"] == "2023-06-01"
        assert headers["Content-Type"] == "application/json"

        # 清理
        del os.environ["ANTHROPIC_API_KEY"]

    def test_convert_messages_system(self):
        """测试系统消息转换。"""
        from ias.providers.messages import ChatMessage, MessageRole

        messages = [
            ChatMessage(role=MessageRole.SYSTEM, content="You are a helpful assistant."),
            ChatMessage(role=MessageRole.USER, content="Hello"),
            ChatMessage(role=MessageRole.ASSISTANT, content="Hi there!"),
        ]

        provider = AnthropicProvider()
        system_prompt, converted = provider._convert_messages(messages)

        assert system_prompt == "You are a helpful assistant."
        assert len(converted) == 2
        assert converted[0]["role"] == "user"
        assert converted[0]["content"] == "Hello"
        assert converted[1]["role"] == "assistant"

    def test_convert_messages_no_system(self):
        """测试无系统消息转换。"""
        from ias.providers.messages import ChatMessage, MessageRole

        messages = [
            ChatMessage(role=MessageRole.USER, content="Hello"),
        ]

        provider = AnthropicProvider()
        system_prompt, converted = provider._convert_messages(messages)

        assert system_prompt == ""
        assert len(converted) == 1
        assert converted[0]["role"] == "user"

    def test_get_supported_models(self):
        """测试获取支持的模型列表。"""
        provider = AnthropicProvider()
        models = provider.get_supported_models()

        assert isinstance(models, list)
        assert len(models) > 0
        assert "claude-3-5-sonnet-20241022" in models
        assert "claude-3-opus-20240229" in models

    def test_get_model_info(self):
        """测试获取模型信息。"""
        provider = AnthropicProvider()

        info = provider.get_model_info("claude-3-5-sonnet-20241022")

        assert "name" in info
        assert "context_window" in info
        assert info["supports_vision"] is True

    def test_get_model_info_unknown(self):
        """测试获取未知模型信息。"""
        provider = AnthropicProvider()

        info = provider.get_model_info("unknown-model")

        assert "name" in info
        assert info["name"] == "unknown-model"

    def test_default_model(self):
        """测试默认模型。"""
        assert DEFAULT_MODEL == "claude-3-5-sonnet-20241022"
