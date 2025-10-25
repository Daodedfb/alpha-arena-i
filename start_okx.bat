@echo off
chcp 65001 >nul
setlocal

echo.
echo ========================================
echo   Alpha Arena - OKX Trading Bot
echo ========================================
echo.

REM 设置UTF-8编码
set PYTHONIOENCODING=utf-8

REM 清除可能存在的旧环境变量（强制从.env重新加载）
set DEEPSEEK_API_KEY=
set OKX_API_KEY=
set OKX_API_SECRET=
set OKX_PASSPHRASE=

REM 检查虚拟环境
if not exist "venv\Scripts\python.exe" (
    echo [ERROR] 虚拟环境不存在，请先运行: python -m venv venv
    pause
    exit /b 1
)

REM 检查.env文件
if not exist ".env" (
    echo [WARNING] .env 文件不存在！
    echo.
    echo 请创建 .env 文件并配置以下参数：
    echo.
    echo OKX_API_KEY=你的API密钥
    echo OKX_API_SECRET=你的Secret密钥
    echo OKX_PASSPHRASE=你的Passphrase
    echo OKX_TESTNET=false
    echo DEEPSEEK_API_KEY=你的DeepSeek密钥
    echo TRADING_SYMBOLS=BTC-USDT-SWAP,ETH-USDT-SWAP,SOL-USDT-SWAP
    echo.
    pause
    exit /b 1
)

echo [OK] 正在启动 Alpha Arena Bot...
echo.

REM 激活虚拟环境并运行
call venv\Scripts\activate.bat
python alpha_arena_bot.py

pause

