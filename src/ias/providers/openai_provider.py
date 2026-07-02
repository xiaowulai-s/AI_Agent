"""OpenAI Provider（GPT 系列，OpenAI 兼容协议）。"""

from __future__ import annotations

from ias.providers._openai_compat import OpenAICompatibleProvider


class OpenAIProvider(OpenAICompatibleProvider):
    def __init__(
        self,
        api_key_env: str = "OPENAI_API_KEY",
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4o-mini",
        timeout: float = 60.0,
    ) -> None:
        super().__init__("openai", base_url, model, api_key_env, timeout)
