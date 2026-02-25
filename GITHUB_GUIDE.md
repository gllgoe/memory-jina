# GitHub 上传指南

## 准备工作

### 1. 确认 Git 已安装
✅ 已检测到 Git 版本：2.51.2.windows.1

### 2. 准备 GitHub 账号
- 访问 https://github.com 并登录/注册
- 创建 Personal Access Token（如果使用 HTTPS）
  - Settings → Developer settings → Personal access tokens → Tokens (classic)
  - 生成新 Token，勾选 `repo` 权限

---

## 步骤 1：初始化 Git 仓库

在项目目录中打开终端（PowerShell 或 CMD）：

```powershell
cd C:\Users\user\.picoclaw\workspace\skills\memory-jina
git init
```

---

## 步骤 2：添加文件到暂存区

```powershell
git add .
```

这会添加所有文件（除了 .gitignore 中排除的文件）

---

## 步骤 3：创建首次提交

```powershell
git commit -m "Initial commit: Memory Jina - 智能记忆系统"
```

---

## 步骤 4：在 GitHub 创建新仓库

1. 访问 https://github.com/new
2. 填写仓库信息：
   - Repository name: `memory-jina`
   - Description: `基于Jina API的智能记忆系统，支持向量存储、语义检索`
   - Public/Private: 选择你想要的可见性
3. 点击 "Create repository"

---

## 步骤 5：推送到 GitHub

### 方式 A：使用 HTTPS（推荐）

```powershell
git remote add origin https://github.com/你的用户名/memory-jina.git
git branch -M main
git push -u origin main
```

如果需要输入密码，输入你的 Personal Access Token

### 方式 B：使用 SSH（需要配置 SSH 密钥）

```powershell
git remote add origin git@github.com:你的用户名/memory-jina.git
git branch -M main
git push -u origin main
```

---

## 常用 Git 命令

| 命令 | 说明 |
|------|------|
| `git status` | 查看状态 |
| `git add .` | 添加所有更改 |
| `git commit -m "消息"` | 提交更改 |
| `git push` | 推送到远程 |
| `git pull` | 拉取最新更改 |
| `git log` | 查看提交历史 |

---

## 推送后的下一步

1. ✅ 在 GitHub 仓库添加 README.md（已包含）
2. ✅ 添加 LICENSE 文件（推荐 MIT）
3. 📝 可以添加 Issues 模板
4. 🏷️ 添加 Release 标记版本

---

## .gitignore 说明

当前 .gitignore 已配置排除：
- `data/config.json` - 保护 API Key
- `data/memories.db` - 本地数据库
- `__pycache__/` - Python 缓存
- `*.pyc` - 编译文件
- `.env` - 环境变量

---

## 一键脚本（可选）

如果你想一键执行以上步骤，可以运行：

```powershell
# Windows PowerShell
cd C:\Users\user\.picoclaw\workspace\skills\memory-jina
git init
git add .
git commit -m "Initial commit: Memory Jina - 智能记忆系统"
git remote add origin https://github.com/你的用户名/memory-jina.git
git branch -M main
git push -u origin main
```

⚠️ 记得把 `你的用户名` 替换成你的 GitHub 用户名！