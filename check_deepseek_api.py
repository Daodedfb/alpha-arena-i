#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DeepSeek API 配置检查工具
"""

import os
import requests
from dotenv import load_dotenv

def check_deepseek_api():
    """检查DeepSeek API配置"""
    
    print("=" * 70)
    print("  DeepSeek API 配置检查工具")
    print("=" * 70)
    print()
    
    # 加载环境变量
    load_dotenv()
    
    api_key = os.getenv('DEEPSEEK_API_KEY')
    
    print("📋 当前配置:")
    print("-" * 70)
    
    if not api_key:
        print("❌ DEEPSEEK_API_KEY: 未配置")
        print()
        print("⚠️  请按照以下步骤配置：")
        print()
        print("1️⃣  获取DeepSeek API密钥:")
        print("   访问: https://platform.deepseek.com/")
        print("   • 注册/登录账号")
        print("   • 进入「API Keys」页面")
        print("   • 点击「Create API Key」创建密钥")
        print("   • 复制生成的API密钥")
        print()
        print("2️⃣  配置API密钥:")
        print("   在项目根目录创建 .env 文件，添加:")
        print("   DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
        print()
        print("3️⃣  检查余额:")
        print("   DeepSeek提供$5免费额度，用完后需要充值")
        print("   充值地址: https://platform.deepseek.com/top_up")
        print()
        print("=" * 70)
        return False
    
    # API密钥已配置
    masked_key = api_key[:10] + "..." + api_key[-4:] if len(api_key) > 14 else "***"
    print(f"✓ DEEPSEEK_API_KEY: {masked_key}")
    print()
    
    # 测试API连接
    print("🔍 正在测试API连接...")
    print("-" * 70)
    
    try:
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'model': 'deepseek-chat',
            'messages': [
                {'role': 'user', 'content': 'Hello'}
            ],
            'max_tokens': 10
        }
        
        response = requests.post(
            'https://api.deepseek.com/v1/chat/completions',
            headers=headers,
            json=data,
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ API连接成功！")
            print()
            result = response.json()
            if 'usage' in result:
                print(f"📊 Token使用情况:")
                print(f"   输入: {result['usage'].get('prompt_tokens', 0)} tokens")
                print(f"   输出: {result['usage'].get('completion_tokens', 0)} tokens")
                print(f"   总计: {result['usage'].get('total_tokens', 0)} tokens")
            print()
            print("=" * 70)
            print("✅ 配置检查完成！您的DeepSeek API配置正确。")
            print("=" * 70)
            return True
            
        elif response.status_code == 401:
            print("❌ API认证失败！")
            print()
            print("可能的原因:")
            print("1. API密钥无效或已过期")
            print("2. API密钥格式错误")
            print()
            print("解决方案:")
            print("• 检查.env文件中的DEEPSEEK_API_KEY是否正确")
            print("• 重新生成API密钥: https://platform.deepseek.com/")
            print("• 确认API密钥以 'sk-' 开头")
            
        elif response.status_code == 429:
            print("⚠️  API调用频率超限！")
            print()
            print("解决方案:")
            print("• 等待一段时间后再试")
            print("• 检查账户余额是否充足")
            
        elif response.status_code == 402:
            print("⚠️  账户余额不足！")
            print()
            print("解决方案:")
            print("• 前往充值: https://platform.deepseek.com/top_up")
            print("• 新用户有$5免费额度")
            
        else:
            print(f"❌ API请求失败: HTTP {response.status_code}")
            print(f"响应: {response.text}")
        
        print()
        print("=" * 70)
        return False
        
    except requests.exceptions.Timeout:
        print("❌ 连接超时！")
        print()
        print("解决方案:")
        print("• 检查网络连接")
        print("• 确认可以访问 https://api.deepseek.com")
        return False
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    try:
        success = check_deepseek_api()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n已取消检查。")
        exit(1)

