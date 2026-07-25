"""设置环境变量并运行 IAS 的包装脚本

使用前请先设置环境变量：
    set DEEPSEEK_API_KEY=your_api_key_here
"""
import os
import sys

# 检查环境变量
if not os.environ.get('DEEPSEEK_API_KEY') or os.environ.get('DEEPSEEK_API_KEY') == 'your_deepseek_api_key_here':
    print("[WARNING] DEEPSEEK_API_KEY is not set or using default placeholder.")
    print("Please set your API key:")
    print("  Windows: set DEEPSEEK_API_KEY=your_api_key_here")
    print("  Linux/Mac: export DEEPSEEK_API_KEY=your_api_key_here")
    print("Or configure it in config/provider.yaml\n")

# 导入并运行 IAS
from ias.interface.cli import app

if __name__ == "__main__":
    app()
