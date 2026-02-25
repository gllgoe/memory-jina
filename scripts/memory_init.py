#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - Initialize Memory System
初始化记忆系统和数据库
"""

import sqlite3
import os
import sys
import json
import argparse
from pathlib import Path

# Windows 控制台编码修复
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def load_config(config_path):
    """加载配置文件"""
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def save_config(config_path, config):
    """保存配置文件"""
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def init_database(db_path):
    """初始化数据库"""
    # 确保目录存在
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    # 创建数据库连接
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 创建表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS memories (
            id TEXT PRIMARY KEY,
            text TEXT NOT NULL,
            vector BLOB NOT NULL,
            category TEXT NOT NULL,
            importance REAL DEFAULT 0.5,
            scope TEXT DEFAULT 'global',
            timestamp INTEGER NOT NULL,
            metadata TEXT
        )
    ''')

    # 创建索引
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON memories(category)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_scope ON memories(scope)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON memories(timestamp)')

    conn.commit()
    conn.close()

    print(f"✅ 数据库已初始化: {db_path}")


def main():
    parser = argparse.ArgumentParser(description='初始化 Memory Jina 系统')
    parser.add_argument('--api-key', help='Jina API Key')
    parser.add_argument('--model', default='jina-embeddings-v3', help='Embedding 模型')
    parser.add_argument('--dimension', type=int, default=1024, help='Embedding 维度')
    parser.add_argument('--db-path', default='data/memories.db', help='数据库路径')
    parser.add_argument('--config', default='data/config.json', help='配置文件路径')
    parser.add_argument('--auto-capture', action='store_true', default=True, help='启用自动捕获')
    parser.add_argument('--auto-recall', action='store_true', default=True, help='启用自动召回')

    args = parser.parse_args()

    # 加载或创建配置
    config = load_config(args.config) or {}

    # 更新配置
    if args.api_key:
        config['jina_api_key'] = args.api_key
    config['embedding_model'] = args.model
    config['embedding_dimension'] = args.dimension
    config['db_path'] = args.db_path
    config['auto_capture'] = args.auto_capture
    config['auto_recall'] = args.auto_recall
    config['max_recall_results'] = config.get('max_recall_results', 5)
    config['min_similarity'] = config.get('min_similarity', 0.7)
    config['categories'] = config.get('categories', ['fact', 'preference', 'decision', 'entity', 'other'])

    # 保存配置
    save_config(args.config, config)
    print(f"✅ 配置已保存: {args.config}")

    # 初始化数据库
    init_database(args.db_path)

    # 显示配置摘要
    print("\n📋 配置摘要:")
    print(f"  模型: {config['embedding_model']}")
    print(f"  维度: {config['embedding_dimension']}")
    print(f"  数据库: {config['db_path']}")
    print(f"  自动捕获: {config['auto_capture']}")
    print(f"  自动召回: {config['auto_recall']}")


if __name__ == '__main__':
    main()