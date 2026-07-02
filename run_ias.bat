@echo off
REM 设置 DeepSeek API Key（请替换为您的实际 API Key）
set DEEPSEEK_API_KEY=your_deepseek_api_key_here
call .venv\Scripts\python.exe -m ias %*
