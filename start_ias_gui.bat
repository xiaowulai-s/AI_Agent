@echo off
setlocal

echo ========================================
echo IAS GUI Starter
echo ========================================
echo.

REM Set environment variable
set STEPFUN_API_KEY=uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs
set PYTHONIOENCODING=utf-8

echo Starting IAS GUI...
echo.

REM Launch IAS GUI
.venv\Scripts\python.exe -m ias gui

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] IAS GUI failed to start, error code: %ERRORLEVEL%
    pause
    exit /b %ERRORLEVEL%
)

endlocal
