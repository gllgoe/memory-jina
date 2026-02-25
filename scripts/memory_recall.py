#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - Recall Memory
从数据库检索记忆
"""

import sqlite3
import os
import sys
import json
import argparse
import requests
import numpy as np
from datetime import datetime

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


def cosine_similarity(a, b):
    """计算余弦相似度"""
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def recall_memories(db_path, query, category=None, scope=None, limit=5, min_similarity=0.7, api_key=None, model=None):
    """从数据库检索记忆"""
    # 获取查询向量
    query_embedding = np.array(get_embedding(query, api_key, model))

    # 连接数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 构建查询
    sql = 'SELECT id, text, vector, category, importance, scope, timestamp, metadata FROM memories WHERE 1=1'
    params = []

    if category:
        sql += ' AND category = ?'
        params.append(category)

    if scope:
        sql += ' AND scope = ?'
        params.append(scope)

    cursor.execute(sql, params)
    rows = cursor.fetchall()

    # 计算相似度并排序
    results = []
    for row in rows:
        memory_id, text, vector_blob, category, importance, scope, timestamp, metadata = row

        # 解码向量
        stored_embedding = np.frombuffer(vector_blob, dtype=np.float32)

        # 计算余弦相似度
        similarity = cosine_similarity(query_embedding, stored_embedding)

        # 应用重要性权重
        adjusted_score = similarity * (0.7 + 0.3 * importance)

        # 时间衰减 (30天半衰期)
        age_days = (datetime.now().timestamp() * 1000 - timestamp) / (1000 * 60 * 60 * 24)
        time_decay = 0.5 + 0.5 * np.exp(-age_days / 30)
        final_score = adjusted_score * time_decay

        if final_score >= min_similarity:
            results.append({
                'id': memory_id,
                'text': text,
                'category': category,
                'importance': importance,
                'scope': scope,
                'similarity': float(similarity),
                'score': float(final_score),
                'timestamp': datetime.fromtimestamp(timestamp / 1000).isoformat(),
                'metadata': json.loads(metadata) if metadata else None
            })

    # 按分数排序
    results.sort(key=lambda x: x['score'], reverse=True)

    # 限制结果数量
    results = results[:limit]

    conn.close()

    return results


def format_results(results, json_output=False):
    """格式化输出结果"""
    if json_output:
        return json.dumps(results, ensure_ascii=False, indent=2)

    if not results:
        return "ℹ️ 未找到相关记忆"

    output = []
    output.append(f"找到 {len(results)} 条相关记忆:\n")

    # 表头
    output.append(f"{'ID':<20} {'内容':<40} {'分类':<12} {'相似度':<8} {'时间'}")
    output.append("-" * 100)

    # 数据行
    for r in results:
        text_preview = r['text'][:40] + '...' if len(r['text']) > 40 else r['text']
        output.append(f"{r['id']:<20} {text_preview:<40} {r['category']:<12} {r['similarity']:.2f}   {r['timestamp'][:10]}")

    return '\n'.join(output)


def main():
    parser = argparse.ArgumentParser(description='检索记忆')
    parser.add_argument('--query', help='查询文本')
    parser.add_argument('--category', choices=['fact', 'preference', 'decision', 'entity', 'other'], help='过滤分类')
    parser.add_argument('--scope', help='过滤作用域')
    parser.add_argument('--limit', type=int, default=5, help='返回结果数量')
    parser.add_argument('--min-similarity', type=float, default=0.7, help='最小相似度阈值')
    parser.add_argument('--config', default='data/config.json', help='配置文件路径')
    parser.add_argument('--json', action='store_true', help='JSON格式输出')
    parser.add_argument('--auto', action='store_true', help='自动模式（用于自动召回）')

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

    if not args.query:
        print("❌ 请提供 --query 参数")
        return

    # 自动模式使用配置中的参数
    if args.auto:
        args.limit = config.get('max_recall_results', args.limit)
        args.min_similarity = config.get('min_similarity', args.min_similarity)

    try:
        results = recall_memories(
            db_path=db_path,
            query=args.query,
            category=args.category,
            scope=args.scope,
            limit=args.limit,
            min_similarity=args.min_similarity,
            api_key=api_key,
            model=model
        )

        if args.auto:
            # 自动模式返回简化的上下文
            if results:
                context = "<relevant-memories>\n"
                for r in results:
                    context += f"- {r['text']} ({r['timestamp'][:10]})\n"
                context += "</relevant-memories>"
                print(context)
            else:
                print("")
        else:
            print(format_results(results, args.json))

    except Exception as e:
        print(f"❌ 检索失败: {e}")


if __name__ == '__main__':
    main()