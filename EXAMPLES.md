# Memory Jina 使用示例

## 📝 基础使用

### 1. 存储记忆

```bash
# 存储偏好
python scripts/memory_store.py --text "我喜欢喝咖啡，尤其是意式浓缩" --category "preference" --importance 0.8

# 存储事实
python scripts/memory_store.py --text "我是一名软件工程师" --category "fact" --importance 0.6

# 存储决策
python scripts/memory_store.py --text "我决定每天早上跑步30分钟" --category "decision" --importance 0.8

# 存储实体
python scripts/memory_store.py --text "我的猫叫咪咪" --category "entity" --importance 0.6
```

### 2. 检索记忆

```bash
# 简单查询
python scripts/memory_recall.py --query "咖啡"

# 按分类过滤
python scripts/memory_recall.py --query "我" --category "preference"

# 调整相似度阈值
python scripts/memory_recall.py --query "跑步" --min-similarity 0.5

# 限制返回数量
python scripts/memory_recall.py --query "我" --limit 10
```

### 3. 查看统计

```bash
python scripts/memory_stats.py
```

### 4. 删除记忆

```bash
# 通过 ID 删除
python scripts/memory_forget.py --id "mem_20250225_001"

# 通过查询删除
python scripts/memory_forget.py --query "咖啡" --confirm
```

---

## 🤖 自动功能

### 自动召回

在对话开始时自动检索相关记忆：

```bash
python auto_recall.py "我的生日是什么时候"
```

输出：
```
<relevant-memories>
- 用户的生日是1985年3月25日 (2025-02-20)
</relevant-memories>
```

### 自动捕获

从对话中自动提取重要信息：

```bash
python auto_capture.py "我每天早上都喝咖啡。我的猫叫咪咪。"
```

---

## 📊 实际场景示例

### 场景 1: 记住用户信息

```bash
# 用户说：记住我住在北京市朝阳区
python scripts/memory_store.py --text "我住在北京市朝阳区" --category "fact"

# 用户问：我住在哪里？
python scripts/memory_recall.py --query "住在哪里"
```

### 场景 2: 记住用户偏好

```bash
# 用户说：我喜欢看科幻电影
python scripts/memory_store.py --text "我喜欢看科幻电影" --category "preference" --importance 0.8

# 用户问：推荐一些电影
python scripts/memory_recall.py --query "电影"
```

### 场景 3: 记住用户的决定

```bash
# 用户说：我决定下个月去日本旅行
python scripts/memory_store.py --text "我决定下个月去日本旅行" --category "decision" --importance 0.9

# 用户问：我的旅行计划是什么？
python scripts/memory_recall.py --query "旅行计划"
```

### 场景 4: 批量处理对话

```bash
# 模拟一段对话
conversation="用户: 你好，我是张三。我是一名医生，平时喜欢打网球。我打算下个月去欧洲旅行。"

# 自动捕获
python auto_capture.py "$conversation"

# 查看结果
python scripts/memory_stats.py
```

---

## 🎯 高级用法

### 调整相似度阈值

```bash
# 更严格的匹配（只返回高度相关的）
python scripts/memory_recall.py --query "咖啡" --min-similarity 0.8

# 更宽松的匹配（返回更多可能相关的）
python scripts/memory_recall.py --query "咖啡" --min-similarity 0.3
```

### JSON 输出

```bash
# 获取 JSON 格式的结果，便于程序处理
python scripts/memory_recall.py --query "我" --json
```

### 按作用域过滤

```bash
# 只检索特定作用域的记忆
python scripts/memory_recall.py --query "我" --scope "user:123"
```

---

## 🔧 故障排除

### 问题 1: API 调用失败

```bash
# 检查 API Key 是否正确
cat data/config.json

# 测试网络连接
curl https://api.jina.ai
```

### 问题 2: 没有找到相关记忆

```bash
# 降低相似度阈值
python scripts/memory_recall.py --query "xxx" --min-similarity 0.3

# 查看所有记忆
python scripts/memory_recall.py --query "" --min-similarity 0 --limit 100
```

### 问题 3: 数据库错误

```bash
# 重新初始化数据库
python scripts/memory_init.py
```