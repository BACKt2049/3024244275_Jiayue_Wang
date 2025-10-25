"""
文件整理系统基本使用示例
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from file_organizer_agent import FileOrganizerAgent


async def example_basic_organization():
    """基本文件整理示例"""
    print("📁 基本文件整理示例")
    print("=" * 50)

    # 创建文件整理代理
    agent = await FileOrganizerAgent.create(
        target_path="./test_files",  # 测试目录
        strategy="smart",            # 智能分类
        backup_enabled=True,         # 创建备份
        dry_run=True                 # 预览模式
    )

    # 执行整理任务
    result = await agent.run("请帮我整理这个目录下的文件，按智能分类策略")

    print("整理结果:")
    print(result)

    # 清理资源
    await agent.cleanup()


async def example_classify_by_type():
    """按类型分类示例"""
    print("\n📂 按类型分类示例")
    print("=" * 50)

    agent = await FileOrganizerAgent.create(
        target_path="./test_files",
        strategy="by_type",
        backup_enabled=True,
        dry_run=True
    )

    result = await agent.run("请按文件类型整理这个目录")
    print("分类结果:")
    print(result)

    await agent.cleanup()


async def example_duplicate_detection():
    """重复文件检测示例"""
    print("\n🔍 重复文件检测示例")
    print("=" * 50)

    agent = await FileOrganizerAgent.create(
        target_path="./test_files",
        strategy="smart",
        backup_enabled=False,
        dry_run=True
    )

    # 使用重复文件检测工具
    result = await agent.available_tools.execute(
        name="duplicate_detector",
        tool_input={
            "path": "./test_files",
            "method": "hash",
            "action": "report"
        }
    )

    print("重复文件检测结果:")
    print(result)

    await agent.cleanup()


async def example_file_analysis():
    """文件分析示例"""
    print("\n📊 文件分析示例")
    print("=" * 50)

    agent = await FileOrganizerAgent.create()

    # 使用文件分析工具
    result = await agent.available_tools.execute(
        name="file_analyzer",
        tool_input={
            "path": "./test_files",
            "recursive": True,
            "include_hidden": False
        }
    )

    print("文件分析结果:")
    print(result)

    await agent.cleanup()


async def example_file_cleaning():
    """文件清理示例"""
    print("\n🧹 文件清理示例")
    print("=" * 50)

    agent = await FileOrganizerAgent.create()

    # 使用文件清理工具
    result = await agent.available_tools.execute(
        name="file_cleaner",
        tool_input={
            "path": "./test_files",
            "cleanup_types": ["temp", "empty", "old"],
            "max_age_days": 30,
            "dry_run": True
        }
    )

    print("文件清理结果:")
    print(result)

    await agent.cleanup()


async def main():
    """运行所有示例"""
    print("🤖 文件整理系统示例")
    print("=" * 60)

    try:
        # 创建测试目录
        test_dir = Path("./test_files")
        test_dir.mkdir(exist_ok=True)

        # 创建一些测试文件
        (test_dir / "document.pdf").write_text("测试PDF文档")
        (test_dir / "image.jpg").write_text("测试图片")
        (test_dir / "video.mp4").write_text("测试视频")
        (test_dir / "temp.tmp").write_text("临时文件")
        (test_dir / "empty.txt").write_text("")

        print("✅ 测试文件已创建")

        # 运行示例
        await example_basic_organization()
        await example_classify_by_type()
        await example_duplicate_detection()
        await example_file_analysis()
        await example_file_cleaning()

        print("\n🎉 所有示例运行完成!")

    except Exception as e:
        print(f"❌ 示例运行失败: {str(e)}")
    finally:
        # 清理测试文件
        import shutil
        if Path("./test_files").exists():
            shutil.rmtree("./test_files")
            print("🧹 测试文件已清理")


if __name__ == "__main__":
    asyncio.run(main())
