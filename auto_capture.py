#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - Auto Capture
对话结束时自动捕获重要信息
"""

import subprocess
import sys
import os

# Windows 控制台编码修复
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def auto_capture(conversation_text, max_count=3, config_path='data/config.json'):
    """
    自动捕获对话中的重要信息

    Args:
        conversation_text: 对话历史文本
        max_count: 最大捕获数量
        config_path: 配置文件路径

    Returns:
        捕获的记忆数量
    """
    # 获取当前脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # 检查配置文件是否存在
    config_full_path = os.path.join(script_dir, config_path)
    if not os.path.exists(config_full_path):
        return 0

    # 调用 memory_store.py 的自动捕获模式
    result = subprocess.run(
        [
            sys.executable, os.path.join(script_dir, 'scripts/memory_store.py'),
            '--auto-capture',
            '--conversation', conversation_text,
            '--max-count', str(max_count),
            '--config', config_full_path
        ],
        capture_output=True,
        text=True,
        encoding='utf-8',
        cwd=script_dir
    )

    if result.returncode == 0:
        # 解析输出中的记忆数量
        output = result.stdout
        if "自动捕获了" in output:
            try:
                count = int(output.split("自动捕获了")[1].split("条")[0])
                return count
            except:
                pass
    return 0


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description='自动捕获重要信息')
    parser.add_argument('conversation', help='对话历史文本')
    parser.add_argument('--max-count', type=int, default=3, help='最大捕获数量')
    parser.add_argument('--config', default='data/config.json', help='配置文件路径')

    args = parser.parse_args()

    count = auto_capture(
        conversation_text=args.conversation,
        max_count=args.max_count,
        config_path=args.config
    )

    print(f"✅ 自动捕获完成，共捕获 {count} 条记忆")


if __name__ == '__main__':
    main()