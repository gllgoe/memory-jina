#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Jina - 打包脚本
创建可分享的项目包（不包含敏感信息）
"""

import os
import shutil
import zipfile
import sys
from pathlib import Path
from datetime import datetime

# Windows 控制台编码修复
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 需要包含的文件和目录
INCLUDE_FILES = [
    'README.md',
    'DEPLOY.md',
    'SKILL.md',
    'install.py',
    'auto_recall.py',
    'auto_capture.py',
    '.gitignore',
]

INCLUDE_DIRS = [
    'scripts',
]

# 需要排除的文件和目录
EXCLUDE_FILES = [
    'data/config.json',
    'data/memories.db',
]

EXCLUDE_DIRS = [
    '__pycache__',
    '.git',
    '.idea',
    '.vscode',
]


def create_package():
    """创建打包文件"""
    print("📦 正在打包 Memory Jina...")

    # 检查当前目录
    if not all(Path(f).exists() for f in INCLUDE_FILES):
        print("❌ 请在 memory-jina 项目根目录运行此脚本")
        return False

    # 创建包名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    package_name = f"memory-jina-{timestamp}.zip"

    # 检查是否已存在
    if os.path.exists(package_name):
        print(f"⚠️  文件已存在: {package_name}")
        overwrite = input("是否覆盖? (y/n): ").strip().lower()
        if overwrite != 'y':
            print("取消打包")
            return False

    # 创建 ZIP 文件
    with zipfile.ZipFile(package_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 添加文件
        for file in INCLUDE_FILES:
            if os.path.exists(file):
                zipf.write(file)
                print(f"  ✅ {file}")

        # 添加目录
        for dir_name in INCLUDE_DIRS:
            if os.path.exists(dir_name):
                for root, dirs, files in os.walk(dir_name):
                    # 过滤排除的目录
                    dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

                    for file in files:
                        if not file.endswith('.pyc'):
                            file_path = os.path.join(root, file)
                            zipf.write(file_path)
                            print(f"  ✅ {file_path}")

        # 添加空的 data 目录（不含敏感文件）
        zipf.write('data/.gitkeep' if os.path.exists('data/.gitkeep') else 'data/',
                   'data/.gitkeep' if os.path.exists('data/.gitkeep') else 'data/')
        print(f"  ✅ data/ (空目录)")

    print(f"\n✅ 打包完成: {package_name}")
    print(f"\n📝 分享说明:")
    print(f"   1. 将 {package_name} 发送给他人")
    print(f"   2. 对方解压后运行: python install.py")
    print(f"   3. 输入他们自己的 Jina API Key")
    print(f"\n⚠️  提醒: 包中不包含 config.json 和 memories.db")

    return True


def main():
    """主函数"""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║           Memory Jina - 项目打包工具                       ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
""")

    # 检查是否在正确的目录
    if not os.path.exists('install.py'):
        print("❌ 请在 memory-jina 项目根目录运行此脚本")
        return

    # 创建空目录占位
    if not os.path.exists('data/.gitkeep'):
        Path('data/.gitkeep').touch()

    # 打包
    create_package()


if __name__ == '__main__':
    main()