"""IAS GUI 启动脚本（StepFun 版本）

设置环境变量并启动 IAS GUI
"""
import os
import sys

# 设置 StepFun API Key
os.environ['STEPFUN_API_KEY'] = 'uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs'

# 启动 GUI
from ias.interface.gui import main

if __name__ == "__main__":
    main()
