#!/usr/bin/env python3
"""
文件整理系统 - 简化修复版本
避免复杂的工具调用问题
"""

import argparse
import asyncio
import sys
import os
from pathlib import Path
from collections import defaultdict
import shutil
from datetime import datetime

def analyze_files(target_path):
    """分析文件"""
    print("🔍 分析文件...")

    target_path = Path(target_path)
    if not target_path.exists():
        print(f"❌ 目录不存在: {target_path}")
        return None, None

    files = []
    for file_path in target_path.rglob("*"):
        if file_path.is_file():
            files.append(file_path)

    print(f"📊 发现 {len(files)} 个文件")

    # 按扩展名分类
    extensions = defaultdict(int)
    sizes = defaultdict(int)

    for file_path in files:
        ext = file_path.suffix.lower() or "无扩展名"
        extensions[ext] += 1
        sizes[ext] += file_path.stat().st_size

    print("\n📁 文件类型分布:")
    for ext, count in sorted(extensions.items()):
        size_mb = sizes[ext] / (1024 * 1024)
        print(f"  {ext}: {count} 个文件 ({size_mb:.2f} MB)")

    return files, extensions

def suggest_organization(files, strategy="smart"):
    """建议整理方案"""
    print(f"\n💡 整理建议 (策略: {strategy}):")

    # 文件类型映射
    type_mapping = {
        '.pdf': 'Documents',
        '.doc': 'Documents',
        '.docx': 'Documents',
        '.txt': 'Documents',
        '.rtf': 'Documents',
        '.jpg': 'Images',
        '.jpeg': 'Images',
        '.png': 'Images',
        '.gif': 'Images',
        '.bmp': 'Images',
        '.mp4': 'Videos',
        '.avi': 'Videos',
        '.mov': 'Videos',
        '.mkv': 'Videos',
        '.py': 'Code',
        '.js': 'Code',
        '.html': 'Code',
        '.css': 'Code',
        '.java': 'Code',
        '.cpp': 'Code',
        '.tmp': 'Temp',
        '.bak': 'Temp',
        '.log': 'Temp',
        '.temp': 'Temp'
    }

    operations = []
    temp_files = []
    empty_files = []

    for file_path in files:
        ext = file_path.suffix.lower()
        file_size = file_path.stat().st_size

        # 检查空文件
        if file_size == 0:
            empty_files.append(file_path)
            operations.append(f"删除空文件: {file_path.name}")
            continue

        # 检查临时文件
        if ext in ['.tmp', '.bak', '.log', '.temp'] or file_path.name.startswith('~'):
            temp_files.append(file_path)
            operations.append(f"删除临时文件: {file_path.name}")
            continue

        # 按类型分类
        if ext in type_mapping:
            target_dir = type_mapping[ext]
            operations.append(f"移动 {file_path.name} 到 {target_dir}/ 目录")
        else:
            operations.append(f"移动 {file_path.name} 到 Others/ 目录")

    # 显示操作建议
    for i, op in enumerate(operations[:10], 1):
        print(f"  {i}. {op}")

    if len(operations) > 10:
        print(f"  ... 还有 {len(operations) - 10} 个操作")

    print(f"\n📈 统计:")
    print(f"  - 总文件数: {len(files)}")
    print(f"  - 空文件: {len(empty_files)}")
    print(f"  - 临时文件: {len(temp_files)}")
    print(f"  - 建议操作: {len(operations)}")

    return operations

def execute_organization(files, operations, dry_run=True):
    """执行整理操作"""
    if dry_run:
        print("\n✅ 预览模式 - 未实际执行操作")
        return

    print("\n⚠️ 实际执行模式 - 开始整理文件...")

    # 创建目录结构
    directories = set()
    for op in operations:
        if "移动到" in op:
            parts = op.split("移动到")
            if len(parts) > 1:
                dir_name = parts[1].split("/")[0].strip()
                directories.add(dir_name)

    # 创建目录
    for dir_name in directories:
        dir_path = Path(dir_name)
        if not dir_path.exists():
            dir_path.mkdir(exist_ok=True)
            print(f"📁 创建目录: {dir_name}")

    # 执行文件操作
    success_count = 0
    for file_path in files:
        try:
            ext = file_path.suffix.lower()
            file_size = file_path.stat().st_size

            # 删除空文件
            if file_size == 0:
                file_path.unlink()
                print(f"🗑️ 删除空文件: {file_path.name}")
                success_count += 1
                continue

            # 删除临时文件
            if ext in ['.tmp', '.bak', '.log', '.temp'] or file_path.name.startswith('~'):
                file_path.unlink()
                print(f"🗑️ 删除临时文件: {file_path.name}")
                success_count += 1
                continue

            # 移动文件到对应目录
            if ext in ['.pdf', '.doc', '.docx', '.txt', '.rtf']:
                target_dir = Path("Documents")
            elif ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                target_dir = Path("Images")
            elif ext in ['.mp4', '.avi', '.mov', '.mkv']:
                target_dir = Path("Videos")
            elif ext in ['.py', '.js', '.html', '.css', '.java', '.cpp']:
                target_dir = Path("Code")
            else:
                target_dir = Path("Others")

            if not target_dir.exists():
                target_dir.mkdir(exist_ok=True)

            new_path = target_dir / file_path.name
            shutil.move(str(file_path), str(new_path))
            print(f"📁 移动文件: {file_path.name} -> {target_dir.name}/")
            success_count += 1

        except Exception as e:
            print(f"❌ 处理文件失败 {file_path.name}: {e}")

    print(f"\n✅ 整理完成! 成功处理 {success_count} 个文件")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="File Organizer - 简化修复版本")
    parser.add_argument("--target", type=str, required=True, help="目标目录路径")
    parser.add_argument("--strategy", type=str, default="smart",
                       choices=["smart", "by_type", "by_date", "by_size"],
                       help="整理策略")
    parser.add_argument("--dry-run", action="store_true", help="预览模式")
    parser.add_argument("--execute", action="store_true", help="实际执行（谨慎使用）")

    args = parser.parse_args()

    print("🎯 File Organizer - 简化修复版本")
    print("=" * 50)
    print(f"📁 目标目录: {args.target}")
    print(f"📋 整理策略: {args.strategy}")
    print(f"👀 预览模式: {args.dry_run}")
    print(f"⚡ 实际执行: {args.execute}")
    print("=" * 50)

    # 分析文件
    files, extensions = analyze_files(args.target)
    if not files:
        print("📭 目录中没有文件")
        return

    # 建议整理方案
    operations = suggest_organization(files, args.strategy)

    if args.dry_run:
        print("\n✅ 预览完成")
        print("💡 要实际执行，请使用 --execute 参数")
    elif args.execute:
        print("\n⚠️ 实际执行模式")
        print("💡 建议先使用 --dry-run 预览")
        execute_organization(files, operations, dry_run=False)
    else:
        print("\n💡 使用 --dry-run 预览或 --execute 执行")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断操作")
    except Exception as e:
        print(f"❌ 程序异常: {e}")
        sys.exit(1)
