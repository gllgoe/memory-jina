#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - Auto Recall
对话开始时自动检索相关记忆
"""

import subprocess
import sys
import os
import json

# Windows 控制台编码修复
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def auto_recall(user_message, limit=3, min_similarity=0.6, config_path='data/config.json'):
    """
    自动召回相关记忆

    Args:
        user_message: 用户的消息文本
        limit: 返回的最大记忆数量
        min_similarity: 最小相似度阈值
        config_path: 配置文件路径

    Returns:
        格式化的记忆上下文字符串，如果没有相关记忆则返回空字符串
    """
    # 获取当前脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # 检查配置文件是否存在
    config_full_path = os.path.join(script_dir, config_path)
    if not os.path.exists(config_full_path):
        return ""

    # 调用 memory_recall.py
    result = subprocess.run(
        [
            sys.executable, os.path.join(script_dir, 'scripts/memory_recall.py'),
            '--query', user_message,
            '--limit', str(limit),
            '--min-similarity', str(min_similarity),
            '--auto',
            '--config', config_full_path
        ],
        capture_output=True,
        text=True,
        encoding='utf-8',
        cwd=script_dir
    )

    if result.returncode == 0:
        return result.stdout.strip()
    else:
        # 错误时不影响对话，返回空字符串
        return ""


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description='自动召回相关记忆')
    parser.add_argument('message', help='用户消息')
    parser.add_argument('--limit', type=int, default=3, help='最大记忆数量')
    parser.add_argument('--min-similarity', type=float, default=0.4, help='最小相似度')
    parser.add_argument('--config', default='data/config.json', help='配置文件路径')

    args = parser.parse_args()

    result = auto_recall(
        user_message=args.message,
        limit=args.limit,
        min_similarity=args.min_similarity,
        config_path=args.config
    )

    print(result)


if __name__ == '__main__':
    main()