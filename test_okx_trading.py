#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OKX交易功能测试脚本
测试所有关键功能是否正常工作
"""

import os
from dotenv import load_dotenv
from okx_client import OKXClient
from market_analyzer import MarketAnalyzer

def test_all_functions():
    """测试所有关键功能"""
    
    print("=" * 70)
    print("  OKX 交易功能完整测试")
    print("=" * 70)
    print()
    
    # 加载环境变量
    load_dotenv()
    
    # 初始化客户端
    api_key = os.getenv('OKX_API_KEY')
    api_secret = os.getenv('OKX_API_SECRET')
    passphrase = os.getenv('OKX_PASSPHRASE')
    testnet = os.getenv('OKX_TESTNET', 'false').lower() == 'true'
    
    client = OKXClient(
        api_key=api_key,
        api_secret=api_secret,
        passphrase=passphrase,
        testnet=testnet
    )
    
    analyzer = MarketAnalyzer(client)
    
    # 测试交易对
    test_symbol = 'BTC-USDT-SWAP'
    
    print(f"测试交易对: {test_symbol}")
    print("-" * 70)
    print()
    
    # 测试1: 获取账户余额
    print("1️⃣  测试账户余额查询...")
    try:
        balance = client.get_futures_usdt_balance()
        print(f"   ✅ 成功 - 余额: ${balance:,.2f} USDT")
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        return False
    print()
    
    # 测试2: 获取当前价格
    print("2️⃣  测试当前价格查询...")
    try:
        price = analyzer.get_current_price(test_symbol)
        print(f"   ✅ 成功 - 当前价格: ${price:,.2f}")
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        return False
    print()
    
    # 测试3: 获取24小时行情
    print("3️⃣  测试24小时行情查询...")
    try:
        ticker = client.get_futures_24h_ticker(test_symbol)
        print(f"   ✅ 成功")
        print(f"      最新价: ${ticker['lastPrice']}")
        print(f"      涨跌幅: {ticker['priceChangePercent']}%")
        print(f"      24h最高: ${ticker['highPrice']}")
        print(f"      24h最低: ${ticker['lowPrice']}")
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        return False
    print()
    
    # 测试4: 获取K线数据
    print("4️⃣  测试K线数据查询...")
    try:
        df = analyzer.get_kline_data(test_symbol, '1h', limit=10)
        if len(df) > 0:
            print(f"   ✅ 成功 - 获取到 {len(df)} 条K线数据")
            print(f"      最新收盘价: ${df.iloc[-1]['close']:,.2f}")
        else:
            print(f"   ⚠️  警告: K线数据为空")
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        return False
    print()
    
    # 测试5: 计算技术指标
    print("5️⃣  测试技术指标计算...")
    try:
        df = analyzer.get_kline_data(test_symbol, '1h', limit=100)
        
        # RSI
        rsi = analyzer.calculate_rsi(df, period=14)
        print(f"   ✅ RSI(14): {rsi.iloc[-1]:.2f}")
        
        # MACD
        macd_line, signal_line, histogram = analyzer.calculate_macd(df)
        print(f"   ✅ MACD: {macd_line.iloc[-1]:.2f}")
        
        # 布林带
        upper, middle, lower = analyzer.calculate_bollinger_bands(df)
        print(f"   ✅ 布林带: 上轨=${upper.iloc[-1]:,.2f}, 中轨=${middle.iloc[-1]:,.2f}, 下轨=${lower.iloc[-1]:,.2f}")
        
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        return False
    print()
    
    # 测试6: 获取持仓
    print("6️⃣  测试持仓查询...")
    try:
        positions = client.get_active_positions()
        print(f"   ✅ 成功 - 当前持仓数: {len(positions)}")
        if positions:
            for pos in positions:
                symbol = pos.get('instId', 'N/A')
                pos_amt = float(pos.get('pos', 0))
                direction = 'LONG' if pos_amt > 0 else 'SHORT'
                print(f"      • {symbol}: {direction}")
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        return False
    print()
    
    # 测试7: 获取账户配置
    print("7️⃣  测试账户配置查询...")
    try:
        config = client.get_account_config()
        if config.get('code') == '0':
            print(f"   ✅ 成功")
        else:
            print(f"   ⚠️  警告: {config}")
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        return False
    print()
    
    print("=" * 70)
    print("✅ 所有测试通过！系统运行正常。")
    print("=" * 70)
    print()
    print("🚀 您现在可以启动交易机器人了：")
    print("   start_okx.bat")
    print()
    
    return True


if __name__ == '__main__':
    try:
        success = test_all_functions()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n已取消测试。")
        exit(1)
    except Exception as e:
        print(f"\n\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

