#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - 快速安装配置脚本
帮助新用户快速配置记忆系统
"""

import os
import sys
import json
import subprocess
from pathlib import Path

# Windows 控制台编码修复
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def print_banner():
    """打印欢迎横幅"""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║           Memory Jina - 快速安装向导                       ║
║                                                           ║
║           基于 Jina API 的智能记忆系统                     ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
"""
    print(banner)


def check_python_version():
    """检查 Python 版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ 需要 Python 3.7 或更高版本")
        print(f"   当前版本: {sys.version}")
        return False
    print(f"✅ Python 版本: {sys.version.split()[0]}")
    return True


def check_dependencies():
    """检查依赖包"""
    print("\n📦 检查依赖包...")

    required = ['requests', 'numpy']
    missing = []

    for package in required:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} (未安装)")
            missing.append(package)

    if missing:
        print(f"\n⚠️  缺少依赖包: {', '.join(missing)}")
        install = input("是否现在安装? (y/n): ").strip().lower()
        if install == 'y':
            print(f"\n📥 正在安装...")
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install'
            ] + missing)
            print("✅ 安装完成!")
            return True
        else:
            print("❌ 请手动安装: pip install " + ' '.join(missing))
            return False

    return True


def setup_api_key():
    """配置 API Key"""
    print("\n🔑 配置 Jina API Key")
    print("   获取 API Key: https://jina.ai/")

    api_key = input("请输入你的 Jina API Key: ").strip()

    if not api_key:
        print("❌ API Key 不能为空")
        return None

    # 验证 API Key 格式
    if not api_key.startswith('jina_'):
        print("⚠️  API Key 格式似乎不正确（通常以 'jina_' 开头）")
        confirm = input("继续使用这个 API Key? (y/n): ").strip().lower()
        if confirm != 'y':
            return None

    return api_key


def create_config(api_key):
    """创建配置文件"""
    config_path = Path('data/config.json')
    config_dir = config_path.parent

    # 创建 data 目录
    config_dir.mkdir(exist_ok=True)

    # 检查配置文件是否存在
    if config_path.exists():
        print(f"\n⚠️  配置文件已存在: {config_path}")
        overwrite = input("是否覆盖? (y/n): ").strip().lower()
        if overwrite != 'y':
            print("保留现有配置文件")
            return True

    # 默认配置
    config = {
        "jina_api_key": api_key,
        "embedding_model": "jina-embeddings-v3",
        "embedding_dimension": 1024,
        "db_path": "data/memories.db",
        "auto_capture": True,
        "auto_recall": True,
        "max_recall_results": 5,
        "min_similarity": 0.4,
        "categories": ["fact", "preference", "decision", "entity", "other"]
    }

    # 写入配置文件
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

    print(f"✅ 配置文件已创建: {config_path}")
    return True


def initialize_database():
    """初始化数据库"""
    print("\n🗄️  初始化数据库...")

    if not os.path.exists('scripts/memory_init.py'):
        print("❌ 找不到初始化脚本")
        return False

    try:
        subprocess.run(
            [sys.executable, 'scripts/memory_init.py'],
            check=True,
            capture_output=True,
            text=True
        )
        print("✅ 数据库初始化完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 数据库初始化失败: {e}")
        return False


def run_test():
    """运行测试"""
    print("\n🧪 运行测试...")

    try:
        # 测试存储
        result = subprocess.run(
            [sys.executable, 'scripts/memory_store.py',
             '--text', '这是一条测试记忆',
             '--category', 'fact'],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            print(f"❌ 存储测试失败: {result.stderr}")
            return False

        print("✅ 存储测试通过")

        # 测试检索
        result = subprocess.run(
            [sys.executable, 'scripts/memory_recall.py',
             '--query', '测试',
             '--min-similarity', '0.3'],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            print(f"❌ 检索测试失败: {result.stderr}")
            return False

        print("✅ 检索测试通过")
        return True

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def print_success():
    """打印成功信息"""
    success = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║                  ✅ 安装配置完成！                          ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

📚 使用示例:

  # 存储记忆
  python scripts/memory_store.py --text "我喜欢喝咖啡" --category "preference"

  # 检索记忆
  python scripts/memory_recall.py --query "咖啡"

  # 查看统计
  python scripts/memory_stats.py

  # 自动召回
  python auto_recall.py "我的生日是什么时候"

  # 自动捕获
  python auto_capture.py "我每天早上都喝咖啡"

📖 更多信息请查看:
   - README.md: 项目说明
   - DEPLOY.md: 部署指南
   - SKILL.md: 技能文档

🔗 相关链接:
   - Jina 官网: https://jina.ai/
   - Picoclaw: https://github.com/sipeed/picoclaw
"""
    print(success)


def main():
    """主函数"""
    print_banner()

    # 检查 Python 版本
    if not check_python_version():
        sys.exit(1)

    # 检查依赖
    if not check_dependencies():
        sys.exit(1)

    # 配置 API Key
    api_key = setup_api_key()
    if not api_key:
        print("\n❌ 配置失败，请重新运行脚本")
        sys.exit(1)

    # 创建配置文件
    if not create_config(api_key):
        sys.exit(1)

    # 初始化数据库
    if not initialize_database():
        print("\n⚠️  数据库初始化失败，请手动运行: python scripts/memory_init.py")

    # 运行测试
    if not run_test():
        print("\n⚠️  测试失败，请检查配置")

    # 打印成功信息
    print_success()


if __name__ == '__main__':
    main()