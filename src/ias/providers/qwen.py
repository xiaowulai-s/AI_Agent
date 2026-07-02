"""Qwen（通义千问）Provider，基于阿里云 DashScope OpenAI 兼容模式。"""

from __future__ import annotations

from ias.providers._openai_compat import OpenAICompatibleProvider


class QwenProvider(OpenAICompatibleProvider):
    def __init__(
        self,
        api_key_env: str = "DASHSCOPE_API_KEY",
        base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1",
        model: str = "qwen-plus",
        timeout: float = 60.0,
    ) -> None:
        super().__init__("qwen", base_url, model, api_key_env, timeout)
