#!/usr/bin/env python3
"""
快速测试脚本 - 验证基本功能
"""

import os
import sys
from pathlib import Path

def test_imports():
    """测试导入"""
    print("🔍 测试导入...")

    try:
        # 测试基本模块
        import argparse
        import asyncio
        from pathlib import Path
        print("✅ 基本模块导入成功")

        # 测试OpenManus路径
        sys.path.insert(0, str(Path(__file__).parent.parent / "openmanus"))
        print("✅ OpenManus路径添加成功")

        # 测试OpenManus模块
        try:
            from app.logger import logger
            print("✅ OpenManus logger导入成功")
        except ImportError as e:
            print(f"⚠️ OpenManus logger导入失败: {e}")

        return True

    except Exception as e:
        print(f"❌ 导入测试失败: {e}")
        return False

def test_file_operations():
    """测试文件操作"""
    print("\n🔍 测试文件操作...")

    try:
        # 创建测试目录
        test_dir = Path("test_files")
        test_dir.mkdir(exist_ok=True)
        print("✅ 测试目录创建成功")

        # 创建测试文件
        test_files = [
            "document.pdf",
            "image.jpg",
            "video.mp4",
            "script.py",
            "temp.tmp",
            "empty.txt"
        ]

        for file_name in test_files:
            file_path = test_dir / file_name
            if file_name == "empty.txt":
                file_path.write_text("")
            else:
                file_path.write_text(f"测试内容: {file_name}")
            print(f"✅ 创建测试文件: {file_name}")

        # 分析文件
        files = list(test_dir.rglob("*"))
        files = [f for f in files if f.is_file()]
        print(f"✅ 发现 {len(files)} 个测试文件")

        return True, test_dir

    except Exception as e:
        print(f"❌ 文件操作测试失败: {e}")
        return False, None

def test_simple_organizer():
    """测试简化整理器"""
    print("\n🔍 测试简化整理器...")

    try:
        # 导入简化测试脚本
        sys.path.insert(0, str(Path(__file__).parent))
        from test_simple import analyze_files, suggest_organization

        # 使用测试目录
        test_dir = Path("test_files")
        if not test_dir.exists():
            print("❌ 测试目录不存在")
            return False

        # 分析文件
        files, extensions = analyze_files(test_dir)
        print(f"✅ 文件分析完成: {len(files)} 个文件")

        # 建议整理
        operations = suggest_organization(files, "smart")
        print(f"✅ 整理建议生成: {len(operations)} 个操作")

        return True

    except Exception as e:
        print(f"❌ 简化整理器测试失败: {e}")
        return False

def cleanup_test_files():
    """清理测试文件"""
    print("\n🧹 清理测试文件...")

    try:
        test_dir = Path("test_files")
        if test_dir.exists():
            import shutil
            shutil.rmtree(test_dir)
            print("✅ 测试文件清理完成")
        return True

    except Exception as e:
        print(f"⚠️ 清理失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🧪 File Organizer 快速测试")
    print("=" * 50)

    # 测试导入
    import_success = test_imports()

    # 测试文件操作
    file_success, test_dir = test_file_operations()

    # 测试简化整理器
    if file_success:
        organizer_success = test_simple_organizer()
    else:
        organizer_success = False

    # 清理测试文件
    cleanup_test_files()

    # 总结
    print("\n📊 测试结果总结:")
    print(f"  导入测试: {'✅ 通过' if import_success else '❌ 失败'}")
    print(f"  文件操作: {'✅ 通过' if file_success else '❌ 失败'}")
    print(f"  整理器: {'✅ 通过' if organizer_success else '❌ 失败'}")

    if import_success and file_success and organizer_success:
        print("\n🎉 所有测试通过！")
        print("💡 可以运行: python test_simple.py --target your_directory --dry-run")
    else:
        print("\n⚠️ 部分测试失败，请检查环境配置")

    return import_success and file_success and organizer_success

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️ 测试被中断")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 测试异常: {e}")
        sys.exit(1)
