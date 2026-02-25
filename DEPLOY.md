# Memory Jina 部署指南

## 快速开始

### 1. 克隆/复制项目

将整个 `memory-jina` 文件夹复制到目标电脑。

### 2. 安装依赖

```bash
pip install requests numpy
```

### 3. 获取 Jina API Key

1. 访问 https://jina.ai/
2. 注册账号
3. 获取免费的 API Key

### 4. 配置 API Key

有两种方式设置 API Key：

#### 方式 A：直接修改配置文件（推荐）

编辑 `data/config.json`，替换 `jina_api_key`：

```json
{
  "jina_api_key": "你的_Jina_API_Key_在这里",
  "embedding_model": "jina-embeddings-v3",
  "embedding_dimension": 1024,
  "db_path": "data/memories.db",
  "auto_capture": true,
  "auto_recall": true,
  "max_recall_results": 5,
  "min_similarity": 0.7,
  "categories": ["fact", "preference", "decision", "entity", "other"]
}
```

#### 方式 B：使用环境变量

```bash
# Windows
set JINA_API_KEY=你的_Jina_API_Key_在这里

# Linux/Mac
export JINA_API_KEY="你的_Jina_API_Key_在这里"
```

### 5. 初始化数据库

```bash
python scripts/memory_init.py
```

### 6. 测试

```bash
# 存储测试
python scripts/memory_store.py --text "这是一条测试记忆" --category "fact"

# 检索测试
python scripts/memory_recall.py --query "测试"

# 查看统计
python scripts/memory_stats.py
```

---

## 项目结构

```
memory-jina/
├── SKILL.md              # 技能说明文档
├── README.md             # 项目说明
├── DEPLOY.md             # 部署指南（本文件）
├── data/
│   ├── config.json       # 配置文件（需要修改 API Key）
│   └── memories.db       # 记忆数据库（自动生成）
├── scripts/
│   ├── memory_init.py    # 初始化脚本
│   ├── memory_store.py   # 存储记忆
│   ├── memory_recall.py  # 检索记忆
│   ├── memory_forget.py  # 删除记忆
│   └── memory_stats.py   # 统计信息
├── auto_recall.py        # 自动召回
└── auto_capture.py       # 自动捕获
```

---

## 注意事项

### ⚠️ 不要共享配置文件

`data/config.json` 包含你的 API Key，**不要**把这个文件分享给别人。

### ✅ 分享时需要排除的文件/目录

使用 Git 时，确保 `.gitignore` 包含：

```
data/memories.db
data/config.json
__pycache__/
*.pyc
```

### 🔒 API Key 安全建议

1. **不要提交到代码仓库**
2. **不要在公开场合分享**
3. **定期更换 API Key**

---

## 集成到 Picoclaw

### 1. 将技能放入 Picoclaw

```bash
cp -r memory-jina ~/.picoclaw/workspace/skills/
```

### 2. 配置 Picoclaw

在 Picoclaw 配置中启用该技能。

### 3. 使用方式

通过自然对话使用：
- "记住我喜欢喝咖啡"
- "我之前说过什么关于咖啡的？"
- "删除关于咖啡的记忆"

---

## 常见问题

### Q: API Key 在哪里获取？
A: 访问 https://jina.ai/ 注册账号后即可获取，免费额度足够个人使用。

### Q: 数据库文件可以复制吗？
A: 可以，`memories.db` 可以直接复制到其他电脑使用。

### Q: 支持多个用户吗？
A: 支持，通过配置不同的 `scope` 参数实现用户隔离。

### Q: 可以离线使用吗？
A: 不行，需要联网调用 Jina API 获取向量嵌入。

---

## 技术支持

- GitHub Issues: https://github.com/sipeed/picoclaw/issues
- Jina 文档: https://docs.jina.ai/