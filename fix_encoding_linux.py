#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Linux服务器编码问题修复工具
用于清理损坏的JSON文件并重新开始
"""

import os
import json
import shutil
import time
from pathlib import Path

def backup_file(filename):
    """备份文件"""
    if os.path.exists(filename):
        backup_name = f"{filename}.backup_{int(time.time())}"
        shutil.copy(filename, backup_name)
        print(f"✅ 已备份 {filename} -> {backup_name}")
        return backup_name
    return None

def fix_json_file(filename, default_content=None):
    """修复JSON文件的编码问题"""
    print(f"\n🔧 检查文件: {filename}")
    
    if not os.path.exists(filename):
        print(f"   ℹ️  文件不存在，将使用默认内容创建")
        if default_content is not None:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(default_content, f, indent=2, ensure_ascii=False)
            print(f"   ✅ 已创建 {filename}")
        return True
    
    try:
        # 尝试用UTF-8读取
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"   ✅ 文件格式正确，无需修复")
        return True
    except UnicodeDecodeError as e:
        print(f"   ❌ 编码错误: {e}")
        print(f"   🔄 尝试其他编码...")
        
        # 尝试其他编码
        for encoding in ['gbk', 'gb2312', 'latin-1', 'iso-8859-1']:
            try:
                with open(filename, 'r', encoding=encoding) as f:
                    content = f.read()
                
                # 尝试解析JSON
                try:
                    data = json.loads(content)
                    
                    # 备份原文件
                    backup_file(filename)
                    
                    # 用UTF-8重新写入
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    
                    print(f"   ✅ 已从 {encoding} 转换为 UTF-8")
                    return True
                except json.JSONDecodeError:
                    continue
            except:
                continue
        
        # 所有编码都失败，备份并重新创建
        print(f"   ⚠️  无法修复，将备份并重新创建")
        backup_file(filename)
        
        if default_content is not None:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(default_content, f, indent=2, ensure_ascii=False)
            print(f"   ✅ 已重新创建 {filename}")
        else:
            os.remove(filename)
            print(f"   ✅ 已删除损坏的文件")
        
        return True
        
    except json.JSONDecodeError as e:
        print(f"   ❌ JSON格式错误: {e}")
        
        # 备份并重新创建
        backup_file(filename)
        
        if default_content is not None:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(default_content, f, indent=2, ensure_ascii=False)
            print(f"   ✅ 已重新创建 {filename}")
        else:
            os.remove(filename)
            print(f"   ✅ 已删除损坏的文件")
        
        return True
    
    except Exception as e:
        print(f"   ❌ 未知错误: {e}")
        return False

def main():
    """主函数"""
    print("=" * 70)
    print("  Linux 服务器编码问题修复工具")
    print("=" * 70)
    print()
    print("此工具将:")
    print("1. 检查所有JSON文件的编码")
    print("2. 尝试修复编码问题")
    print("3. 备份无法修复的文件")
    print("4. 重新创建损坏的文件")
    print()
    print("-" * 70)
    print()
    
    # 需要检查的文件
    files_to_fix = [
        ('ai_decisions.json', []),
        ('performance_data.json', {'metrics': {}, 'trades': [], 'portfolio_values': []}),
        ('runtime_state.json', {'total_runtime_minutes': 0, 'start_time': time.time()})
    ]
    
    success_count = 0
    fail_count = 0
    
    for filename, default_content in files_to_fix:
        try:
            if fix_json_file(filename, default_content):
                success_count += 1
            else:
                fail_count += 1
        except Exception as e:
            print(f"   ❌ 处理失败: {e}")
            fail_count += 1
    
    print()
    print("=" * 70)
    print(f"修复完成: {success_count} 个成功, {fail_count} 个失败")
    print("=" * 70)
    print()
    
    if fail_count == 0:
        print("✅ 所有文件检查完毕，现在可以启动机器人了！")
        print()
        print("启动命令:")
        print("  python3 alpha_arena_bot.py")
        print()
    else:
        print("⚠️  部分文件修复失败，请检查错误信息")
    
    # 显示备份文件列表
    backups = list(Path('.').glob('*.backup_*'))
    if backups:
        print()
        print("📦 备份文件列表:")
        for backup in backups:
            size = os.path.getsize(backup) / 1024
            print(f"  • {backup.name} ({size:.1f} KB)")
        print()
        print("提示: 可以在确认一切正常后删除备份文件")
    
    return fail_count == 0

if __name__ == '__main__':
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n已取消修复。")
        exit(1)
    except Exception as e:
        print(f"\n\n修复失败: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

