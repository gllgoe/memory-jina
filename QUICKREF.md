# Memory Jina 快速参考

## 🚀 一键安装

```bash
python install.py
```

## 📝 常用命令

| 功能 | 命令 |
|------|------|
| 存储记忆 | `python scripts/memory_store.py --text "内容" --category "preference"` |
| 检索记忆 | `python scripts/memory_recall.py --query "关键词"` |
| 查看统计 | `python scripts/memory_stats.py` |
| 删除记忆 | `python scripts/memory_forget.py --id "记忆ID"` |
| 自动召回 | `python auto_recall.py "问题"` |
| 自动捕获 | `python auto_capture.py "对话文本"` |

## 📂 分类选项

| 分类 | 说明 |
|------|------|
| `fact` | 事实信息 |
| `preference` | 用户偏好 |
| `decision` | 决策 |
| `entity` | 实体 |
| `other` | 其他 |

## 🔑 获取 API Key

访问: https://jina.ai/

## 📦 分享项目

```bash
python package.py
```

## ⚠️ 注意

- 不要分享 `data/config.json`
- `data/memories.db` 可复制备份
- 需要联网使用