"""DeepSeek Provider（OpenAI 兼容协议）。"""

from __future__ import annotations

from ias.providers._openai_compat import OpenAICompatibleProvider


class DeepSeekProvider(OpenAICompatibleProvider):
    def __init__(
        self,
        api_key_env: str = "DEEPSEEK_API_KEY",
        base_url: str = "https://api.deepseek.com/v1",
        model: str = "deepseek-chat",
        timeout: float = 60.0,
    ) -> None:
        super().__init__("deepseek", base_url, model, api_key_env, timeout)
