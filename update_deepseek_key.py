#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速更新 DeepSeek API 密钥工具
"""

import os
import sys

def update_deepseek_key():
    """交互式更新DeepSeek API密钥"""
    
    print("=" * 70)
    print("  DeepSeek API 密钥更新工具")
    print("=" * 70)
    print()
    print("📝 请按照以下步骤操作：")
    print()
    print("1️⃣  访问 DeepSeek 平台：https://platform.deepseek.com/")
    print("2️⃣  登录您的账户")
    print("3️⃣  进入「API Keys」页面")
    print("4️⃣  创建新的 API Key（删除旧的）")
    print("5️⃣  复制新生成的密钥")
    print()
    print("-" * 70)
    print()
    
    # 获取新密钥
    print("请粘贴您的新 DeepSeek API 密钥：")
    new_key = input().strip()
    
    if not new_key:
        print("❌ 密钥不能为空！")
        return False
    
    if not new_key.startswith('sk-'):
        print("⚠️  警告：密钥格式可能不正确（通常以 sk- 开头）")
        confirm = input("是否继续？(y/n): ").strip().lower()
        if confirm != 'y':
            print("已取消。")
            return False
    
    if len(new_key) < 40:
        print("⚠️  警告：密钥长度可能不正确（通常70+字符）")
        confirm = input("是否继续？(y/n): ").strip().lower()
        if confirm != 'y':
            print("已取消。")
            return False
    
    # 读取现有.env文件
    env_path = '.env'
    env_lines = []
    key_found = False
    
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip().startswith('DEEPSEEK_API_KEY='):
                    env_lines.append(f'DEEPSEEK_API_KEY={new_key}\n')
                    key_found = True
                else:
                    env_lines.append(line)
    
    # 如果没有找到密钥行，添加它
    if not key_found:
        env_lines.append(f'DEEPSEEK_API_KEY={new_key}\n')
    
    # 写入.env文件
    try:
        with open(env_path, 'w', encoding='utf-8') as f:
            f.writelines(env_lines)
        
        print()
        print("✅ API密钥已更新！")
        print()
        print("-" * 70)
        print()
        print("🔍 正在验证新密钥...")
        
        # 验证新密钥
        import requests
        
        headers = {
            'Authorization': f'Bearer {new_key}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'model': 'deepseek-chat',
            'messages': [
                {'role': 'user', 'content': 'Hello'}
            ],
            'max_tokens': 10
        }
        
        try:
            response = requests.post(
                'https://api.deepseek.com/v1/chat/completions',
                headers=headers,
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ 验证成功！新密钥工作正常。")
                print()
                print("=" * 70)
                print("🚀 现在可以启动交易机器人了：")
                print("   start_okx.bat")
                print("=" * 70)
                return True
            elif response.status_code == 401:
                print("❌ 验证失败：密钥无效")
                print()
                print("请检查：")
                print("1. 密钥是否完整复制")
                print("2. 密钥是否已启用")
                print("3. 账户余额是否充足")
                return False
            elif response.status_code == 402:
                print("⚠️  验证失败：账户余额不足")
                print()
                print("请充值您的账户：")
                print("https://platform.deepseek.com/top_up")
                return False
            else:
                print(f"⚠️  验证失败：HTTP {response.status_code}")
                print(f"响应：{response.text}")
                return False
                
        except Exception as e:
            print(f"⚠️  验证失败：{e}")
            print()
            print("密钥已保存，但无法验证连接。")
            print("请检查网络连接后手动运行：python check_deepseek_api.py")
            return False
            
    except Exception as e:
        print(f"❌ 写入文件失败：{e}")
        return False


if __name__ == '__main__':
    try:
        print()
        success = update_deepseek_key()
        print()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n已取消更新。")
        exit(1)
    except Exception as e:
        print(f"\n\n更新失败：{e}")
        import traceback
        traceback.print_exc()
        exit(1)

