#!/bin/bash
# Linux服务器部署脚本

echo "========================================"
echo "  Alpha Arena - Linux 部署脚本"
echo "========================================"
echo ""

# 检查Python版本
echo "1️⃣  检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 python3，请先安装 Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | grep -oP '\d+\.\d+')
echo "✅ Python 版本: $(python3 --version)"
echo ""

# 检查虚拟环境
echo "2️⃣  设置虚拟环境..."
if [ ! -d "venv" ]; then
    echo "   创建虚拟环境..."
    python3 -m venv venv
    echo "   ✅ 虚拟环境已创建"
else
    echo "   ✅ 虚拟环境已存在"
fi
echo ""

# 激活虚拟环境
echo "3️⃣  激活虚拟环境..."
source venv/bin/activate
echo "   ✅ 已激活"
echo ""

# 安装依赖
echo "4️⃣  安装依赖包..."
if [ -f "requirements.txt" ]; then
    pip install --upgrade pip -q
    pip install -r requirements.txt -q
    echo "   ✅ 依赖包已安装"
else
    echo "   ⚠️  未找到 requirements.txt"
fi
echo ""

# 检查.env文件
echo "5️⃣  检查配置文件..."
if [ ! -f ".env" ]; then
    echo "   ⚠️  未找到 .env 文件"
    echo ""
    echo "请创建 .env 文件并配置以下参数："
    echo ""
    echo "# OKX API 配置"
    echo "OKX_API_KEY=your_api_key"
    echo "OKX_API_SECRET=your_api_secret"
    echo "OKX_PASSPHRASE=your_passphrase"
    echo "OKX_TESTNET=false"
    echo ""
    echo "# DeepSeek AI API 配置"
    echo "DEEPSEEK_API_KEY=sk-your_key"
    echo ""
    echo "# 交易配置"
    echo "TRADING_SYMBOLS=BTC-USDT-SWAP,ETH-USDT-SWAP,SOL-USDT-SWAP"
    echo "INITIAL_USDT_BALANCE=10000"
    echo "MAX_POSITION_PCT=10"
    echo "DEFAULT_LEVERAGE=3"
    echo ""
    exit 1
else
    echo "   ✅ .env 文件存在"
fi
echo ""

# 修复编码问题
echo "6️⃣  检查并修复编码问题..."
if [ -f "fix_encoding_linux.py" ]; then
    python3 fix_encoding_linux.py
    echo ""
else
    echo "   ⚠️  未找到 fix_encoding_linux.py"
    echo ""
fi

# 测试API连接
echo "7️⃣  测试API连接..."
echo ""
echo "   测试 OKX API..."
if [ -f "check_okx_api.py" ]; then
    python3 check_okx_api.py
    OKX_STATUS=$?
else
    echo "   ⚠️  未找到 check_okx_api.py"
    OKX_STATUS=1
fi
echo ""

echo "   测试 DeepSeek API..."
if [ -f "check_deepseek_api.py" ]; then
    python3 check_deepseek_api.py
    DEEPSEEK_STATUS=$?
else
    echo "   ⚠️  未找到 check_deepseek_api.py"
    DEEPSEEK_STATUS=1
fi
echo ""

# 检查测试结果
if [ $OKX_STATUS -eq 0 ] && [ $DEEPSEEK_STATUS -eq 0 ]; then
    echo "========================================"
    echo "✅ 部署完成！所有测试通过。"
    echo "========================================"
    echo ""
    echo "🚀 启动机器人:"
    echo "   python3 alpha_arena_bot.py"
    echo ""
    echo "📊 启动Web仪表板:"
    echo "   python3 web_dashboard.py"
    echo ""
    echo "🔄 后台运行（使用 nohup）:"
    echo "   nohup python3 alpha_arena_bot.py > bot.log 2>&1 &"
    echo ""
    echo "📋 查看日志:"
    echo "   tail -f logs/alpha_arena_*.log"
    echo ""
    echo "⏹️  停止机器人:"
    echo "   pkill -f alpha_arena_bot.py"
    echo ""
else
    echo "========================================"
    echo "⚠️  部署完成，但部分测试未通过。"
    echo "========================================"
    echo ""
    if [ $OKX_STATUS -ne 0 ]; then
        echo "❌ OKX API 测试失败"
        echo "   请检查 .env 文件中的 OKX API 配置"
    fi
    if [ $DEEPSEEK_STATUS -ne 0 ]; then
        echo "❌ DeepSeek API 测试失败"
        echo "   请检查 .env 文件中的 DEEPSEEK_API_KEY"
    fi
    echo ""
    echo "修复后，可以手动启动机器人:"
    echo "   python3 alpha_arena_bot.py"
    echo ""
fi

