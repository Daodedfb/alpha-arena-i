#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OKX API 配置检查工具
帮助诊断API配置问题
"""

import os
from dotenv import load_dotenv
from okx_client import OKXClient

def check_api_config():
    """检查OKX API配置"""
    
    print("=" * 60)
    print("  OKX API 配置检查工具")
    print("=" * 60)
    print()
    
    # 加载环境变量
    load_dotenv()
    
    # 读取配置
    api_key = os.getenv('OKX_API_KEY')
    api_secret = os.getenv('OKX_API_SECRET')
    passphrase = os.getenv('OKX_PASSPHRASE')
    testnet = os.getenv('OKX_TESTNET', 'false').lower() == 'true'
    
    print("📋 当前配置:")
    print("-" * 60)
    print(f"OKX_API_KEY:     {'✓ 已配置' if api_key else '✗ 未配置'}")
    print(f"OKX_API_SECRET:  {'✓ 已配置' if api_secret else '✗ 未配置'}")
    print(f"OKX_PASSPHRASE:  {'✓ 已配置' if passphrase else '✗ 未配置'}")
    print(f"OKX_TESTNET:     {testnet} ({'模拟盘' if testnet else '实盘'})")
    print()
    
    # 检查必填项
    if not all([api_key, api_secret, passphrase]):
        print("❌ 错误：API密钥配置不完整！")
        print()
        print("请在 .env 文件中配置：")
        print("  OKX_API_KEY=你的API密钥")
        print("  OKX_API_SECRET=你的Secret密钥")
        print("  OKX_PASSPHRASE=你的Passphrase")
        return False
    
    # 测试API连接
    print("🔍 正在测试API连接...")
    print("-" * 60)
    
    try:
        client = OKXClient(
            api_key=api_key,
            api_secret=api_secret,
            passphrase=passphrase,
            testnet=testnet
        )
        
        # 测试获取账户余额
        balance = client.get_futures_usdt_balance()
        
        print("✅ API连接成功！")
        print()
        print(f"账户余额: ${balance:,.2f} USDT")
        print()
        
        # 获取持仓
        positions = client.get_active_positions()
        print(f"当前持仓数: {len(positions)}")
        
        if positions:
            print()
            print("持仓详情:")
            for pos in positions:
                symbol = pos.get('instId', 'N/A')
                pos_amt = float(pos.get('pos', 0))
                direction = 'LONG' if pos_amt > 0 else 'SHORT'
                unrealized = float(pos.get('upl', 0))
                print(f"  • {symbol}: {direction} | 未实现盈亏: ${unrealized:,.2f}")
        
        print()
        print("=" * 60)
        print("✅ 配置检查完成！您的API配置正确。")
        print("=" * 60)
        return True
        
    except Exception as e:
        error_msg = str(e)
        print("❌ API连接失败！")
        print()
        print(f"错误信息: {error_msg}")
        print()
        
        # 诊断常见错误
        if '50101' in error_msg or 'does not match current environment' in error_msg:
            print("🔧 问题诊断:")
            print("-" * 60)
            print("错误原因: API环境不匹配")
            print()
            print(f"当前配置: OKX_TESTNET={testnet} ({'模拟盘' if testnet else '实盘'})")
            print()
            print("解决方案:")
            print("  1. 登录 OKX 官网")
            print("  2. 进入 'API管理' 查看您的API所在位置")
            print("  3. 修改 .env 文件:")
            print()
            if testnet:
                print("     如果您的API在 '实盘API' 标签下:")
                print("       OKX_TESTNET=false")
            else:
                print("     如果您的API在 '模拟盘API' 标签下:")
                print("       OKX_TESTNET=true")
            print()
            
        elif '50113' in error_msg or 'Invalid Sign' in error_msg:
            print("🔧 问题诊断:")
            print("-" * 60)
            print("错误原因: API签名错误")
            print()
            print("解决方案:")
            print("  1. 检查 OKX_API_KEY 是否完整复制")
            print("  2. 检查 OKX_API_SECRET 是否完整复制")
            print("  3. 检查 OKX_PASSPHRASE 是否正确")
            print("     （Passphrase是您创建API时自己设置的密码）")
            print("  4. 确认没有多余的空格")
            print()
            
        elif '50104' in error_msg or 'Permission Denied' in error_msg:
            print("🔧 问题诊断:")
            print("-" * 60)
            print("错误原因: API权限不足")
            print()
            print("解决方案:")
            print("  1. 登录 OKX 官网 → API管理")
            print("  2. 编辑您的API")
            print("  3. 确保勾选了 '读取' 和 '交易' 权限")
            print()
            
        elif '50112' in error_msg or 'IP Restricted' in error_msg:
            print("🔧 问题诊断:")
            print("-" * 60)
            print("错误原因: IP地址限制")
            print()
            print("解决方案:")
            print("  1. 登录 OKX 官网 → API管理")
            print("  2. 编辑您的API → IP白名单")
            print("  3. 选择 '不限制' 或添加当前IP到白名单")
            print()
        else:
            print("🔧 建议:")
            print("-" * 60)
            print("  1. 仔细检查 .env 文件中的API配置")
            print("  2. 确认API密钥是从OKX官网正确复制的")
            print("  3. 查看完整配置指南: SETUP_GUIDE.md")
            print()
        
        print("=" * 60)
        print("❌ 配置检查失败，请修复上述问题后重试。")
        print("=" * 60)
        return False


if __name__ == '__main__':
    try:
        success = check_api_config()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n已取消检查。")
        exit(1)
    except Exception as e:
        print(f"\n\n未知错误: {e}")
        exit(1)

