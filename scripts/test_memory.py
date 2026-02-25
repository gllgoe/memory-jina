#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - Test Script
测试记忆系统功能
"""

import os
import sys
import subprocess
import json

# 设置 Windows 控制台编码为 UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def run_command(cmd):
    """运行命令并返回输出"""
    print(f"\n🔧 执行: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
    print(result.stdout)
    if result.stderr:
        print(f"⚠️ 错误: {result.stderr}")
    return result.returncode == 0


def main():
    print("🧪 Memory Jina 功能测试")
    print("=" * 50)

    # 获取 API Key
    api_key = os.environ.get('JINA_API_KEY')
    if not api_key:
        print("❌ 请设置 JINA_API_KEY 环境变量")
        print("   示例: export JINA_API_KEY='your_api_key'")
        return

    # 测试 1: 初始化
    print("\n📋 测试 1: 初始化系统")
    if not run_command(f'python scripts/memory_init.py --api-key "{api_key}"'):
        print("❌ 初始化失败")
        return

    # 测试 2: 存储记忆
    print("\n📋 测试 2: 存储记忆")
    run_command(f'python scripts/memory_store.py --text "我喜欢喝咖啡，尤其是意式浓缩" --category "preference" --importance 0.8')
    run_command(f'python scripts/memory_store.py --text "我是一名软件工程师" --category "fact" --importance 0.6')
    run_command(f'python scripts/memory_store.py --text "我决定每天早上跑步30分钟" --category "decision" --importance 0.7')

    # 测试 3: 检索记忆
    print("\n📋 测试 3: 检索记忆")
    run_command('python scripts/memory_recall.py --query "咖啡"')
    run_command('python scripts/memory_recall.py --query "工作"')
    run_command('python scripts/memory_recall.py --query "运动" --category "decision"')

    # 测试 4: 查看统计
    print("\n📋 测试 4: 查看统计")
    run_command('python scripts/memory_stats.py')

    # 测试 5: JSON 输出
    print("\n📋 测试 5: JSON 输出")
    run_command('python scripts/memory_recall.py --query "咖啡" --json')

    # 测试 6: 自动捕获
    print("\n📋 测试 6: 自动捕获")
    conversation = """用户: 我喜欢喝咖啡
助手: 好的，我记住了你喜欢喝咖啡
用户: 我每天早上都会喝一杯
助手: 明白了，这是你的习惯
用户: 我还喜欢吃巧克力"""
    run_command(f'python scripts/memory_store.py --auto-capture --conversation "{conversation}"')

    # 测试 7: 删除记忆（模拟）
    print("\n📋 测试 7: 查询记忆（删除前）")
    run_command('python scripts/memory_forget.py --query "巧克力" --dry-run')

    # 测试 8: 最终统计
    print("\n📋 测试 8: 最终统计")
    run_command('python scripts/memory_stats.py')

    print("\n✅ 测试完成！")


if __name__ == '__main__':
    # 获取脚本所在目录的父目录（项目根目录）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    os.chdir(project_dir)
    main()