"""测试 StepFun API 连接"""
import os
import sys

# 设置 API Key
os.environ['STEPFUN_API_KEY'] = 'uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs'

import asyncio
from ias.providers.stepfun import StepFunProvider
from ias.providers.messages import ChatMessage, Role

async def test():
    print("=" * 60)
    print("StepFun API 连接测试")
    print("=" * 60)
    print(f"\nAPI Key: {os.environ.get('STEPFUN_API_KEY', 'NOT SET')[:20]}...")

    # 创建 Provider
    provider = StepFunProvider()
    print(f"\nProvider: {provider.name}")
    print(f"Model: {provider.default_model}")
    print(f"Configured: {provider.is_configured()}")

    if not provider.is_configured():
        print("\n❌ ERROR: API Key not configured!")
        return

    # 测试调用
    print("\n发送测试请求...")
    try:
        messages = [
            ChatMessage(role=Role.USER, content="你好，请用一句话介绍一下你自己")
        ]

        response = await asyncio.wait_for(
            provider.chat(messages),
            timeout=30.0
        )

        print(f"\n[OK] 连接成功!")
        print(f"Model: {response.model}")
        print(f"Response: {response.content[:100]}...")
        print(f"Tokens: {response.usage.total_tokens if response.usage else 'N/A'}")

    except asyncio.TimeoutError:
        print("\n[ERROR] 超时（30秒）")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)

if __name__ == "__main__":
    asyncio.run(test())
