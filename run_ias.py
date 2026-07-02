"""设置环境变量并运行 IAS 的包装脚本

注意：请将下面的 API Key 替换为您自己的 DeepSeek API Key
获取地址：https://platform.deepseek.com/
"""
import os
import sys

# 设置 DeepSeek API Key（请替换为您的实际 API Key）
os.environ['DEEPSEEK_API_KEY'] = 'your_deepseek_api_key_here'

# 导入并运行 IAS
from ias.interface.cli import app

if __name__ == "__main__":
    app()
