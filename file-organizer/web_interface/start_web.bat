@echo off
echo 🤖 AI智能文件整理系统 - Web界面启动脚本
echo ================================================

REM 检查是否在conda环境中
if "%CONDA_DEFAULT_ENV%"=="" (
    echo ❌ 未检测到conda环境
    echo 请先激活conda环境: conda activate open_manus
    pause
    exit /b 1
)

echo ✅ 当前conda环境: %CONDA_DEFAULT_ENV%

REM 检查main.py是否存在
if not exist "..\main.py" (
    echo ❌ 未找到main.py文件
    echo 请确保在正确的目录中运行此脚本
    pause
    exit /b 1
)

echo ✅ 找到main.py文件

REM 测试main.py
echo 🧪 测试main.py...
python ..\main.py --help >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  main.py可能有问题，但继续启动Web服务器
) else (
    echo ✅ main.py可以正常运行
)

echo.
echo 🚀 启动Web服务器...
echo ================================================
echo 📱 Web界面地址: http://127.0.0.1:5000
echo 🔧 现在前端将真正调用main.py进行文件整理
echo 🐍 运行环境: conda
echo ================================================
echo 按 Ctrl+C 停止服务器
echo.

REM 启动Web服务器
python conda_app.py

pause
