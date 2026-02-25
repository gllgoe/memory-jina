#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - Store Memory
存储记忆到数据库
"""

import sqlite3
import os
import sys
import json
import argparse
import requests
import numpy as np
from datetime import datetime
import uuid
import re

# Windows 控制台编码修复
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def load_config(config_path='data/config.json'):
    """加载配置文件"""
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def get_embedding(text, api_key, model='jina-embeddings-v3'):
    """使用 Jina API 获取文本嵌入"""
    url = 'https://api.jina.ai/v1/embeddings'

    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }

    data = {
        'model': model,
        'input': text,
        'encoding_format': 'float'
    }

    response = requests.post(url, headers=headers, json=data, timeout=30)
    response.raise_for_status()

    result = response.json()
    return result['data'][0]['embedding']


def store_memory(db_path, text, category, importance=0.5, scope='global', metadata=None, api_key=None, model=None):
    """存储记忆到数据库"""
    # 生成唯一ID
    memory_id = f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

    # 获取嵌入向量
    embedding = get_embedding(text, api_key, model)
    vector_bytes = np.array(embedding, dtype=np.float32).tobytes()

    # 时间戳
    timestamp = int(datetime.now().timestamp() * 1000)

    # 连接数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 插入记忆
    cursor.execute('''
        INSERT INTO memories (id, text, vector, category, importance, scope, timestamp, metadata)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (memory_id, text, vector_bytes, category, importance, scope, timestamp, json.dumps(metadata) if metadata else None))

    conn.commit()
    conn.close()

    return memory_id


def auto_capture(conversation_text, max_count=3, db_path='data/memories.db', api_key=None, model=None):
    """从对话中自动捕获重要信息"""
    captured = []

    # 规则1: 检测偏好表达
    preference_patterns = [
        r'我(喜欢|爱|偏爱|偏好|习惯|总是|从不|讨厌|恨)\s*(.+?)[。！？,，\n]',
        r'(喜欢|爱|讨厌|恨)(.+?)[。！？,，\n]',
    ]
    for pattern in preference_patterns:
        matches = re.finditer(pattern, conversation_text)
        for match in matches:
            text = match.group(0).strip()
            if len(text) > 5 and len(text) < 200:  # 过滤太短或太长
                captured.append({
                    'text': text,
                    'category': 'preference',
                    'importance': 0.7
                })

    # 规则2: 检测事实陈述
    fact_patterns = [
        r'我(是|住在|工作于|在.*工作)\s*(.+?)[。！？,，\n]',
        r'我的(职业|工作是)\s*(.+?)[。！？,，\n]',
    ]
    for pattern in fact_patterns:
        matches = re.finditer(pattern, conversation_text)
        for match in matches:
            text = match.group(0).strip()
            if len(text) > 5 and len(text) < 200:
                captured.append({
                    'text': text,
                    'category': 'fact',
                    'importance': 0.6
                })

    # 规则3: 检测决策
    decision_patterns = [
        r'我(决定|打算|计划)\s*(.+?)[。！？,，\n]',
        r'(决定|打算|计划)(.+?)[。！？,，\n]',
    ]
    for pattern in decision_patterns:
        matches = re.finditer(pattern, conversation_text)
        for match in matches:
            text = match.group(0).strip()
            if len(text) > 5 and len(text) < 200:
                captured.append({
                    'text': text,
                    'category': 'decision',
                    'importance': 0.8
                })

    # 规则4: 检测实体
    entity_patterns = [
        r'我的(猫|狗|宠物|朋友|同事)\s*(叫|名字是)\s*(.+?)[。！？,，\n]',
    ]
    for pattern in entity_patterns:
        matches = re.finditer(pattern, conversation_text)
        for match in matches:
            text = match.group(0).strip()
            if len(text) > 5 and len(text) < 200:
                captured.append({
                    'text': text,
                    'category': 'entity',
                    'importance': 0.6
                })

    # 去重
    seen = set()
    unique_captured = []
    for item in captured:
        if item['text'] not in seen:
            seen.add(item['text'])
            unique_captured.append(item)

    # 限制数量
    unique_captured = unique_captured[:max_count]

    # 存储到数据库
    memory_ids = []
    for item in unique_captured:
        try:
            memory_id = store_memory(
                db_path=db_path,
                text=item['text'],
                category=item['category'],
                importance=item['importance'],
                scope='global',
                api_key=api_key,
                model=model
            )
            memory_ids.append({
                'id': memory_id,
                'text': item['text'],
                'category': item['category']
            })
        except Exception as e:
            print(f"⚠️ 存储失败: {e}")

    return memory_ids


def main():
    parser = argparse.ArgumentParser(description='存储记忆')
    parser.add_argument('--text', help='要记忆的文本')
    parser.add_argument('--category', choices=['fact', 'preference', 'decision', 'entity', 'other'], default='other', help='记忆分类')
    parser.add_argument('--importance', type=float, default=0.5, help='重要性 (0.0-1.0)')
    parser.add_argument('--scope', default='global', help='作用域')
    parser.add_argument('--config', default='data/config.json', help='配置文件路径')
    parser.add_argument('--auto-capture', action='store_true', help='自动捕获模式')
    parser.add_argument('--conversation', help='对话历史文本')
    parser.add_argument('--max-count', type=int, default=3, help='自动捕获最大数量')
    parser.add_argument('--metadata', help='JSON格式的元数据')

    args = parser.parse_args()

    # 加载配置
    config = load_config(args.config)
    if not config:
        print("❌ 配置文件不存在，请先运行 memory_init.py")
        return

    api_key = config.get('jina_api_key')
    if not api_key:
        print("❌ 未配置 Jina API Key")
        return

    model = config['embedding_model']
    db_path = config['db_path']

    # 自动捕获模式
    if args.auto_capture:
        if not args.conversation:
            print("❌ 自动捕获模式需要 --conversation 参数")
            return

        print(f"🔍 分析对话文本，自动捕获记忆...")
        memories = auto_capture(
            conversation_text=args.conversation,
            max_count=args.max_count,
            db_path=db_path,
            api_key=api_key,
            model=model
        )

        if memories:
            print(f"\n✅ 自动捕获了 {len(memories)} 条记忆:")
            for m in memories:
                print(f"  - [{m['category']}] {m['text'][:50]}... (ID: {m['id']})")
        else:
            print("ℹ️ 未检测到需要记忆的内容")
        return

    # 手动存储模式
    if not args.text:
        print("❌ 请提供 --text 参数")
        return

    metadata = None
    if args.metadata:
        try:
            metadata = json.loads(args.metadata)
        except json.JSONDecodeError:
            print("⚠️ 元数据格式错误，忽略")

    try:
        memory_id = store_memory(
            db_path=db_path,
            text=args.text,
            category=args.category,
            importance=args.importance,
            scope=args.scope,
            metadata=metadata,
            api_key=api_key,
            model=model
        )

        print(f"✅ 记忆已保存")
        print(f"  ID: {memory_id}")
        print(f"  分类: {args.category}")
        print(f"  重要性: {args.importance}")
        print(f"  作用域: {args.scope}")
    except Exception as e:
        print(f"❌ 存储失败: {e}")


if __name__ == '__main__':
    main()