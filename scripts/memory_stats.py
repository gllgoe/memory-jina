#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - Memory Statistics
查看记忆统计信息
"""

import sqlite3
import os
import sys
import json
import argparse
from datetime import datetime, timedelta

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


def get_memory_stats(db_path):
    """获取记忆统计信息"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 总数
    cursor.execute('SELECT COUNT(*) FROM memories')
    total_count = cursor.fetchone()[0]

    # 按分类统计
    cursor.execute('''
        SELECT category, COUNT(*) as count
        FROM memories
        GROUP BY category
        ORDER BY count DESC
    ''')
    category_stats = {row[0]: row[1] for row in cursor.fetchall()}

    # 按作用域统计
    cursor.execute('''
        SELECT scope, COUNT(*) as count
        FROM memories
        GROUP BY scope
        ORDER BY count DESC
    ''')
    scope_stats = {row[0]: row[1] for row in cursor.fetchall()}

    # 按重要性统计
    cursor.execute('''
        SELECT
            CASE
                WHEN importance >= 0.8 THEN 'high'
                WHEN importance >= 0.5 THEN 'medium'
                ELSE 'low'
            END as level,
            COUNT(*) as count
        FROM memories
        GROUP BY level
        ORDER BY level DESC
    ''')
    importance_stats = {row[0]: row[1] for row in cursor.fetchall()}

    # 最近添加
    cursor.execute('''
        SELECT id, text, category, timestamp
        FROM memories
        ORDER BY timestamp DESC
        LIMIT 5
    ''')
    recent_memories = []
    for row in cursor.fetchall():
        recent_memories.append({
            'id': row[0],
            'text': row[1],
            'category': row[2],
            'timestamp': datetime.fromtimestamp(row[3] / 1000).isoformat()
        })

    # 时间分布 - 最近7天
    cursor.execute('''
        SELECT
            DATE(timestamp / 1000, 'unixepoch') as date,
            COUNT(*) as count
        FROM memories
        WHERE timestamp >= ?
        GROUP BY date
        ORDER BY date DESC
    ''', ((datetime.now() - timedelta(days=7)).timestamp() * 1000,))
    time_distribution = {row[0]: row[1] for row in cursor.fetchall()}

    # 平均重要性
    cursor.execute('SELECT AVG(importance) FROM memories')
    avg_importance = cursor.fetchone()[0] or 0

    # 最早和最新记忆
    cursor.execute('SELECT MIN(timestamp), MAX(timestamp) FROM memories')
    min_ts, max_ts = cursor.fetchone()

    conn.close()

    return {
        'total_count': total_count,
        'category_stats': category_stats,
        'scope_stats': scope_stats,
        'importance_stats': importance_stats,
        'recent_memories': recent_memories,
        'time_distribution': time_distribution,
        'avg_importance': avg_importance,
        'earliest': datetime.fromtimestamp(min_ts / 1000).isoformat() if min_ts else None,
        'latest': datetime.fromtimestamp(max_ts / 1000).isoformat() if max_ts else None
    }


def format_stats(stats, json_output=False):
    """格式化统计信息"""
    if json_output:
        return json.dumps(stats, ensure_ascii=False, indent=2)

    output = []
    output.append("📊 Memory Jina 统计信息")
    output.append("=" * 50)
    output.append("")

    # 总数
    output.append(f"📝 总记忆数: {stats['total_count']}")
    output.append("")

    # 分类统计
    output.append("📂 按分类统计:")
    for category, count in stats['category_stats'].items():
        output.append(f"   - {category}: {count}")
    output.append("")

    # 作用域统计
    if stats['scope_stats']:
        output.append("🌍 按作用域统计:")
        for scope, count in stats['scope_stats'].items():
            output.append(f"   - {scope}: {count}")
        output.append("")

    # 重要性统计
    output.append("⭐ 按重要性统计:")
    for level, count in stats['importance_stats'].items():
        level_name = {'high': '高', 'medium': '中', 'low': '低'}.get(level, level)
        output.append(f"   - {level_name}: {count}")
    output.append(f"   - 平均重要性: {stats['avg_importance']:.2f}")
    output.append("")

    # 时间范围
    if stats['earliest'] and stats['latest']:
        output.append(f"⏰ 时间范围:")
        output.append(f"   - 最早: {stats['earliest'][:10]}")
        output.append(f"   - 最新: {stats['latest'][:10]}")
        output.append("")

    # 最近7天分布
    if stats['time_distribution']:
        output.append("📈 最近7天新增:")
        for date, count in sorted(stats['time_distribution'].items(), reverse=True):
            output.append(f"   - {date}: {count}")
        output.append("")

    # 最近添加
    if stats['recent_memories']:
        output.append("🆕 最近添加:")
        for m in stats['recent_memories']:
            text_preview = m['text'][:40] + '...' if len(m['text']) > 40 else m['text']
            output.append(f"   - [{m['category']}] {text_preview} ({m['timestamp'][:10]})")
        output.append("")

    return '\n'.join(output)


def main():
    parser = argparse.ArgumentParser(description='查看记忆统计')
    parser.add_argument('--config', default='data/config.json', help='配置文件路径')
    parser.add_argument('--json', action='store_true', help='JSON格式输出')

    args = parser.parse_args()

    # 加载配置
    config = load_config(args.config)
    if not config:
        print("❌ 配置文件不存在，请先运行 memory_init.py")
        return

    db_path = config['db_path']

    # 检查数据库是否存在
    if not os.path.exists(db_path):
        print("❌ 数据库不存在，请先运行 memory_init.py")
        return

    try:
        stats = get_memory_stats(db_path)
        print(format_stats(stats, args.json))
    except Exception as e:
        print(f"❌ 获取统计失败: {e}")


if __name__ == '__main__':
    main()