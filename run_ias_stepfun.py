"""设置环境变量并运行 IAS 的包装脚本（StepFun 版本）"""
import os
import sys

# 设置 StepFun API Key
os.environ['STEPFUN_API_KEY'] = 'uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs'

# 导入并运行 IAS
from ias.interface.cli import app

if __name__ == "__main__":
    app()
