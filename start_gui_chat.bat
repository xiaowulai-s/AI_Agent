@echo off
setlocal

echo ========================================
echo IAS GUI with Chat Interface
echo ========================================
echo.

REM 检查环境变量
if "%STEPFUN_API_KEY%"=="" (
    echo [WARNING] STEPFUN_API_KEY environment variable is not set.
    echo.
    echo Please set your API key before starting:
    echo   set STEPFUN_API_KEY=your_api_key_here
    echo.
    echo Or configure it in config/provider.yaml
    echo.
    pause
    exit /b 1
)

set PYTHONIOENCODING=utf-8

echo Starting IAS GUI (Chat Mode)...
echo.

REM 启动 IAS GUI
.venv\Scripts\python.exe -m ias gui

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] IAS GUI failed to start, error code: %ERRORLEVEL%
    pause
    exit /b %ERRORLEVEL%
)

endlocal
