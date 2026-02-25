---
name: memory-jina
description: 基于Jina API的智能记忆系统，支持向量存储、语义检索、自动捕获和召回功能。
---

# Memory Jina Skill

基于 Jina API 的智能记忆系统，为 Picoclaw 提供长期记忆能力。

## When to Use

当用户请求以下操作时调用此技能：
- 存储重要信息（"记住..."、"记住我..."）
- 检索之前的信息（"我之前说过..."、"回忆一下..."）
- 删除特定记忆
- 查看记忆统计信息
- 对话开始时自动检索相关记忆（自动召回）
- 对话结束时自动捕获重要信息（自动捕获）

## Prerequisites

### Python环境要求
```bash
pip install requests numpy
```

### Jina API Key
需要设置环境变量或配置文件中的 Jina API Key：
```bash
export JINA_API_KEY="your_jina_api_key_here"
```

### 依赖检查
在执行任何操作前，先检查依赖是否已安装：
```bash
python -c "import requests, numpy; print('Dependencies OK')"
```

如果未安装，提示用户安装：
```bash
pip install requests numpy
```

## Configuration

记忆技能的配置存储在 `data/config.json`：

```json
{
  "jina_api_key": "your_api_key_here",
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

## Core Modules

### 1. Memory Store (记忆存储)
将文本转换为向量并存储到数据库

### 2. Memory Recall (记忆检索)
基于向量相似度和关键词检索记忆

### 3. Memory Forget (记忆删除)
删除指定的记忆

### 4. Memory Stats (记忆统计)
查看记忆数量、分类统计等

---

## Workflow 1: Initialize Memory System (初始化)

首次使用前需要初始化记忆系统。

### Step 1: Create Database

```bash
python scripts/memory_init.py \
    --api-key "$JINA_API_KEY" \
    --model "jina-embeddings-v3" \
    --db-path "data/memories.db"
```

### Step 2: Verify Installation

```bash
python scripts/memory_stats.py
```

---

## Workflow 2: Store Memory (存储记忆)

用户请求存储信息时使用。

### Step 1: Collect Memory Information

识别以下信息：
- **内容**：要记忆的文本
- **分类**：fact/preference/decision/entity/other
- **重要性**：0.0 - 1.0（可选，默认0.5）
- **作用域**：global/agent:user/custom:name

### Step 2: Generate Embedding

```bash
python scripts/memory_store.py \
    --text "我喜欢喝咖啡，尤其是意式浓缩" \
    --category "preference" \
    --importance 0.8 \
    --scope "global"
```

### Step 3: Confirm Storage

返回记忆 ID 和确认信息：
```
✅ 记忆已保存
ID: mem_20250225_001
分类: preference
重要性: 0.8
```

---

## Workflow 3: Recall Memory (检索记忆)

用户请求检索信息时使用，或自动召回时调用。

### Step 1: Build Query

支持以下查询方式：
- **自然语言查询**："我之前说过什么关于咖啡的？"
- **关键词查询**："咖啡"
- **分类过滤**：只检索特定分类的记忆

### Step 2: Execute Search

```bash
python scripts/memory_recall.py \
    --query "咖啡" \
    --category "preference" \
    --limit 5 \
    --min-similarity 0.7
```

**参数说明：**
- `--query`: 查询文本
- `--category`: 过滤分类（可选）
- `--limit`: 返回结果数量（默认5）
- `--min-similarity`: 最小相似度阈值（默认0.7）
- `--scope`: 作用域过滤（可选）

### Step 3: Present Results

以表格形式呈现检索结果：

| ID | 内容 | 分类 | 相似度 | 时间 |
|----|------|------|--------|------|
| mem_001 | 我喜欢喝咖啡，尤其是意式浓缩 | preference | 0.92 | 2025-02-20 |
| mem_002 | 我每天早上都会喝一杯拿铁 | preference | 0.85 | 2025-02-18 |

---

## Workflow 4: Forget Memory (删除记忆)

用户请求删除记忆时使用。

### Step 1: Identify Memory

通过以下方式识别要删除的记忆：
- **记忆 ID**：直接指定 ID
- **查询匹配**：先搜索，确认后删除

### Step 2: Delete Memory

```bash
python scripts/memory_forget.py \
    --id "mem_20250225_001"
```

或通过查询删除：
```bash
python scripts/memory_forget.py \
    --query "咖啡" \
    --category "preference" \
    --confirm
```

### Step 3: Confirm Deletion

返回删除确认：
```
🗑️ 已删除 1 条记忆
ID: mem_20250225_001
```

---

## Workflow 5: Auto Recall (自动召回)

在对话开始时自动调用，注入相关记忆上下文。

### Step 1: Analyze User Query

从用户的第一条消息中提取关键信息：
- 关键词提取
- 意图识别
- 话题判断

### Step 2: Retrieve Relevant Memories

```bash
python scripts/memory_recall.py \
    --query "$USER_MESSAGE" \
    --auto \
    --limit 3
```

### Step 3: Inject Context

将检索到的记忆注入到对话上下文中：

```
<relevant-memories>
- 你喜欢喝咖啡，尤其是意式浓缩（2025-02-20）
- 你每天早上都会喝一杯拿铁（2025-02-18）
</relevant-memories>
```

---

## Workflow 6: Auto Capture (自动捕获)

在对话结束时自动调用，捕获重要信息。

### Step 1: Analyze Conversation

分析对话内容，识别以下类型的信息：
- **偏好**：用户表达的喜好、习惯
- **事实**：用户提到的个人信息、经历
- **决策**：用户做出的决定
- **实体**：用户提到的重要实体（人名、地名等）

### Step 2: Extract and Deduplicate

提取候选记忆，去重后保留最相关的：

```bash
python scripts/memory_store.py \
    --auto-capture \
    --conversation "$CONVERSATION_HISTORY" \
    --max-count 3
```

### Step 3: Store Memories

自动存储提取的记忆，无需用户确认（或可选择确认）。

---

## Database Schema

SQLite 数据库 `memories.db`：

```sql
CREATE TABLE memories (
    id TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    vector BLOB NOT NULL,
    category TEXT NOT NULL,
    importance REAL DEFAULT 0.5,
    scope TEXT DEFAULT 'global',
    timestamp INTEGER NOT NULL,
    metadata TEXT
);

CREATE INDEX idx_category ON memories(category);
CREATE INDEX idx_scope ON memories(scope);
CREATE INDEX idx_timestamp ON memories(timestamp);
```

---

## Memory Categories (记忆分类)

| 分类 | 描述 | 示例 |
|------|------|------|
| **fact** | 事实信息 | "我在上海工作"、"我是程序员" |
| **preference** | 用户偏好 | "我喜欢喝咖啡"、"我讨厌香菜" |
| **decision** | 决策 | "决定购买MacBook Pro" |
| **entity** | 实体信息 | "我的猫叫咪咪" |
| **other** | 其他 | 任何不适合以上分类的信息 |

---

## Auto Capture Rules (自动捕获规则)

### 规则 1: 检测偏好表达

关键词：喜欢、讨厌、爱、恨、偏爱、偏好、习惯、总是、从不

示例：
- "我喜欢喝咖啡" → 存储 preference
- "我总是早上7点起床" → 存储 preference

### 规则 2: 检测事实陈述

关键词：我是、我在、我在...工作、住在、出生于

示例：
- "我是一名软件工程师" → 存储 fact
- "我住在北京市朝阳区" → 存储 fact

### 规则 3: 检测决策

关键词：决定、打算、计划、要、会

示例：
- "我决定明天开始健身" → 存储 decision
- "计划下个月去旅行" → 存储 decision

### 规则 4: 检测实体

关键词：我的...叫...、名字是、叫...

示例：
- "我的狗叫旺财" → 存储 entity

### 规则 5: 过滤噪音

不捕获以下内容：
- 问候语（"你好"、"Hi"）
- 询问类（"你知道吗"、"怎么样"）
- 拒绝回答
- 重复的确认信息

---

## Output Format

### JSON输出格式

```json
{
  "id": "mem_20250225_001",
  "text": "我喜欢喝咖啡，尤其是意式浓缩",
  "category": "preference",
  "importance": 0.8,
  "scope": "global",
  "similarity": 0.92,
  "timestamp": "2025-02-20T10:30:00Z"
}
```

### 表格输出格式

| ID | 内容 | 分类 | 相似度 | 时间 |
|----|------|------|--------|------|
| mem_001 | 我喜欢喝咖啡 | preference | 0.92 | 2025-02-20 |

---

## Error Handling

### Jina API 错误

如果 Jina API 调用失败：
1. 检查 API Key 是否正确
2. 检查网络连接
3. 尝试重试（最多3次）
4. 如果仍然失败，降级为纯关键词搜索

### 数据库错误

如果数据库操作失败：
1. 检查数据库文件是否存在
2. 检查文件权限
3. 尝试重新初始化数据库

### 嵌入维度不匹配

如果向量维度不匹配：
1. 检查配置的 embedding_dimension
2. 重新初始化数据库
3. 重新存储所有记忆

---

## Best Practices

1. **适量存储**：不要存储所有对话，只存储重要信息
2. **定期清理**：删除重复或过时的记忆
3. **分类准确**：使用正确的分类提高检索精度
4. **重要性标注**：为重要记忆设置更高的 importance 值
5. **作用域隔离**：不同聊天使用不同 scope 避免混淆

---

## Usage Examples

### 示例 1: 存储偏好

用户：记住我喜欢喝意式浓缩咖啡

执行：
```bash
python scripts/memory_store.py \
    --text "我喜欢喝意式浓缩咖啡" \
    --category "preference" \
    --importance 0.8
```

### 示例 2: 检索记忆

用户：我之前说过什么关于咖啡的？

执行：
```bash
python scripts/memory_recall.py --query "咖啡"
```

### 示例 3: 删除记忆

用户：删除关于咖啡的记忆

执行：
```bash
python scripts/memory_forget.py --query "咖啡" --confirm
```

---

## Important Notes

- Jina API 有调用限制，请合理使用
- 向量相似度阈值需要根据实际情况调整
- 自动捕获可能产生误判，建议定期审查
- 数据库文件应定期备份
- 敏感信息（密码、密钥等）不应存储到记忆中