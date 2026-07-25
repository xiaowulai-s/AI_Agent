"""IAS GUI 启动脚本 - 使用真实 API Key

这个脚本会在启动 GUI 前设置环境变量
"""
import os
import sys

# 设置 API Key
os.environ['STEPFUN_API_KEY'] = 'uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs'
os.environ['PYTHONIOENCODING'] = 'utf-8'

print("=" * 60)
print("IAS GUI - 使用真实 StepFun API")
print("=" * 60)
print(f"\nAPI Key: {os.environ.get('STEPFUN_API_KEY', 'NOT SET')[:20]}...")
print(f"Python: {sys.version}")
print("\n正在启动 GUI...\n")

# 导入并启动 GUI
from ias.interface.gui import main

if __name__ == "__main__":
    main()
