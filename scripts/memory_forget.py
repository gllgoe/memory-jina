#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - Forget Memory
从数据库删除记忆
"""

import sqlite3
import os
import sys
import json
import argparse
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


def delete_memory_by_id(db_path, memory_id):
    """通过ID删除记忆"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('SELECT id, text, category FROM memories WHERE id = ?', (memory_id,))
    row = cursor.fetchone()

    if row:
        cursor.execute('DELETE FROM memories WHERE id = ?', (memory_id,))
        conn.commit()
        conn.close()
        return {'id': row[0], 'text': row[1], 'category': row[2]}

    conn.close()
    return None


def search_memories(db_path, query, category=None, scope=None, limit=10):
    """搜索记忆"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    sql = 'SELECT id, text, category, scope, timestamp FROM memories WHERE 1=1'
    params = []

    if category:
        sql += ' AND category = ?'
        params.append(category)

    if scope:
        sql += ' AND scope = ?'
        params.append(scope)

    if query:
        sql += ' AND text LIKE ?'
        params.append(f'%{query}%')

    sql += ' ORDER BY timestamp DESC LIMIT ?'
    params.append(limit)

    cursor.execute(sql, params)
    rows = cursor.fetchall()

    results = []
    for row in rows:
        memory_id, text, category, scope, timestamp = row
        results.append({
            'id': memory_id,
            'text': text,
            'category': category,
            'scope': scope,
            'timestamp': datetime.fromtimestamp(timestamp / 1000).isoformat()
        })

    conn.close()
    return results


def delete_memories_by_query(db_path, query, category=None, scope=None, confirm=False):
    """通过查询删除记忆"""
    results = search_memories(db_path, query, category, scope)

    if not results:
        return 0, []

    if not confirm:
        return len(results), results

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    deleted = []
    for r in results:
        cursor.execute('DELETE FROM memories WHERE id = ?', (r['id'],))
        deleted.append(r)

    conn.commit()
    conn.close()

    return len(deleted), deleted


def format_search_results(results):
    """格式化搜索结果"""
    if not results:
        return "ℹ️ 未找到匹配的记忆"

    output = []
    output.append(f"找到 {len(results)} 条匹配的记忆:\n")

    for i, r in enumerate(results, 1):
        output.append(f"{i}. [{r['category']}] {r['text'][:60]}{'...' if len(r['text']) > 60 else ''}")
        output.append(f"   ID: {r['id']}")
        output.append(f"   时间: {r['timestamp'][:10]}")
        output.append("")

    return '\n'.join(output)


def main():
    parser = argparse.ArgumentParser(description='删除记忆')
    parser.add_argument('--id', help='记忆ID')
    parser.add_argument('--query', help='查询文本')
    parser.add_argument('--category', choices=['fact', 'preference', 'decision', 'entity', 'other'], help='过滤分类')
    parser.add_argument('--scope', help='过滤作用域')
    parser.add_argument('--config', default='data/config.json', help='配置文件路径')
    parser.add_argument('--confirm', action='store_true', help='确认删除')
    parser.add_argument('--dry-run', action='store_true', help='模拟运行，不实际删除')

    args = parser.parse_args()

    # 加载配置
    config = load_config(args.config)
    if not config:
        print("❌ 配置文件不存在，请先运行 memory_init.py")
        return

    db_path = config['db_path']

    # 通过ID删除
    if args.id:
        result = delete_memory_by_id(db_path, args.id)

        if result:
            print(f"🗑️ 已删除记忆")
            print(f"  ID: {result['id']}")
            print(f"  内容: {result['text'][:50]}{'...' if len(result['text']) > 50 else ''}")
            print(f"  分类: {result['category']}")
        else:
            print(f"❌ 未找到ID为 {args.id} 的记忆")
        return

    # 通过查询删除
    if args.query:
        count, results = delete_memories_by_query(
            db_path=db_path,
            query=args.query,
            category=args.category,
            scope=args.scope,
            confirm=args.confirm and not args.dry_run
        )

        if args.dry_run:
            print(f"🔍 模拟运行 - 将删除 {count} 条记忆:\n")
            print(format_search_results(results))
        elif args.confirm:
            print(f"🗑️ 已删除 {count} 条记忆")
            for r in results:
                print(f"  - {r['text'][:50]}{'...' if len(r['text']) > 50 else ''}")
        else:
            print(f"🔍 找到 {count} 条匹配的记忆:\n")
            print(format_search_results(results))
            print("\n💡 使用 --confirm 确认删除，或使用 --id <id> 删除特定记忆")
        return

    print("❌ 请提供 --id 或 --query 参数")


if __name__ == '__main__':
    main()