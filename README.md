# Memory Jina

> 基于 Jina API 的智能记忆系统，为 Picoclaw 提供长期记忆能力

## 🌟 特性

- **语义检索**：使用 Jina Embedding API 实现智能向量检索
- **自动捕获**：从对话中自动提取重要信息
- **自动召回**：根据用户查询自动检索相关记忆
- **分类管理**：支持事实、偏好、决策、实体等多种分类
- **重要性评分**：对记忆进行重要性标注，提高检索精度

## 🚀 快速开始

### 方式一：使用安装向导（推荐）

```bash
python install.py
```

按照提示输入你的 Jina API Key 即可完成配置。

### 方式二：手动配置

1. **安装依赖**
```bash
pip install requests numpy
```

2. **获取 API Key**
   - 访问 https://jina.ai/
   - 注册账号并获取 API Key

3. **配置 API Key**
   - 编辑 `data/config.json`
   - 替换 `jina_api_key` 为你的 API Key

4. **初始化数据库**
```bash
python scripts/memory_init.py
```

## 📖 使用方法

### 存储记忆

```bash
python scripts/memory_store.py --text "我喜欢喝咖啡" --category "preference" --importance 0.8
```

### 检索记忆

```bash
python scripts/memory_recall.py --query "咖啡"
```

### 查看统计

```bash
python scripts/memory_stats.py
```

### 删除记忆

```bash
python scripts/memory_forget.py --id "mem_20250225_001"
```

### 自动召回

```bash
python auto_recall.py "我的生日是什么时候"
```

### 自动捕获

```bash
python auto_capture.py "我每天早上都喝咖啡"
```

## 📂 项目结构

```
memory-jina/
├── install.py             # 安装向导
├── auto_recall.py         # 自动召回
├── auto_capture.py        # 自动捕获
├── data/
│   ├── config.json        # 配置文件（需设置 API Key）
│   └── memories.db        # 记忆数据库
├── scripts/
│   ├── memory_init.py     # 初始化
│   ├── memory_store.py    # 存储
│   ├── memory_recall.py   # 检索
│   ├── memory_forget.py   # 删除
│   └── memory_stats.py    # 统计
├── README.md              # 本文件
├── DEPLOY.md              # 部署指南
└── SKILL.md               # 技能文档
```

## 🎯 记忆分类

| 分类 | 描述 | 示例 |
|------|------|------|
| **fact** | 事实信息 | "我在上海工作"、"我是程序员" |
| **preference** | 用户偏好 | "我喜欢喝咖啡"、"我讨厌香菜" |
| **decision** | 决策 | "决定购买MacBook Pro" |
| **entity** | 实体信息 | "我的猫叫咪咪" |
| **other** | 其他 | 任何不适合以上分类的信息 |

## 🔗 集成到 Picoclaw

1. 将整个 `memory-jina` 文件夹复制到 Picoclaw 的 skills 目录
2. 在 Picoclaw 配置中启用该技能
3. 通过自然对话使用记忆功能

## 📚 文档

- [DEPLOY.md](DEPLOY.md) - 详细的部署指南
- [SKILL.md](SKILL.md) - 技能使用文档

## ⚠️ 注意事项

- **不要分享** `data/config.json`（包含 API Key）
- `data/memories.db` 可以复制备份
- 需要联网使用（调用 Jina API）

## 🔗 相关链接

- [Jina AI](https://jina.ai/) - 向量嵌入服务
- [Picoclaw](https://github.com/sipeed/picoclaw) - 轻量级 AI 助手

## 📄 许可证

MIT License