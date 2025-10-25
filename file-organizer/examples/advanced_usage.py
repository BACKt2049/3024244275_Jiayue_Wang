"""
文件整理系统高级使用示例
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from file_organizer_agent import FileOrganizerAgent


async def example_custom_classification():
    """自定义分类规则示例"""
    print("🎯 自定义分类规则示例")
    print("=" * 50)

    agent = await FileOrganizerAgent.create(
        target_path="./advanced_test",
        strategy="smart",
        backup_enabled=True,
        dry_run=True
    )

    # 使用自定义分类规则
    result = await agent.available_tools.execute(
        name="file_classifier",
        tool_input={
            "analysis_result": {
                "files": [
                    {"name": "project.py", "type": "code", "size": 1024},
                    {"name": "report.pdf", "type": "document", "size": 2048},
                    {"name": "photo.jpg", "type": "image", "size": 512}
                ],
                "file_types": {"code": 1, "document": 1, "image": 1}
            },
            "strategy": "smart",
            "custom_rules": {
                "开发项目": ["code"],
                "工作文档": ["document"],
                "个人照片": ["image"]
            }
        }
    )

    print("自定义分类结果:")
    print(result)

    await agent.cleanup()


async def example_batch_operations():
    """批量操作示例"""
    print("\n⚡ 批量操作示例")
    print("=" * 50)

    agent = await FileOrganizerAgent.create(
        target_path="./batch_test",
        strategy="by_type",
        backup_enabled=True,
        dry_run=False  # 实际执行
    )

    # 创建测试文件
    test_files = [
        "documents/report1.pdf",
        "documents/report2.docx",
        "images/photo1.jpg",
        "images/photo2.png",
        "videos/movie1.mp4",
        "videos/movie2.avi"
    ]

    for file_path in test_files:
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        Path(file_path).write_text(f"测试文件: {file_path}")

    print("✅ 测试文件已创建")

    # 执行批量整理
    result = await agent.run("请批量整理这些文件，按类型分类")

    print("批量整理结果:")
    print(result)

    await agent.cleanup()


async def example_statistics_report():
    """统计报告示例"""
    print("\n📈 统计报告示例")
    print("=" * 50)

    agent = await FileOrganizerAgent.create()

    # 生成详细统计报告
    result = await agent.available_tools.execute(
        name="file_statistics",
        tool_input={
            "analysis_result": {
                "total_files": 100,
                "total_directories": 10,
                "total_size": 1024 * 1024 * 100,  # 100MB
                "file_types": {
                    "image": 30,
                    "document": 25,
                    "video": 20,
                    "audio": 15,
                    "code": 10
                },
                "date_distribution": {
                    "2024-01-15": 20,
                    "2024-01-16": 25,
                    "2024-01-17": 30,
                    "2024-01-18": 25
                }
            },
            "organization_result": {
                "summary": {
                    "successful": 95,
                    "failed": 5,
                    "directories_created": 8
                }
            },
            "format": "text"
        }
    )

    print("统计报告:")
    print(result)

    await agent.cleanup()


async def example_advanced_cleaning():
    """高级清理示例"""
    print("\n🧽 高级清理示例")
    print("=" * 50)

    agent = await FileOrganizerAgent.create()

    # 创建各种类型的测试文件
    test_dir = Path("./cleanup_test")
    test_dir.mkdir(exist_ok=True)

    # 创建临时文件
    (test_dir / "temp.tmp").write_text("临时文件")
    (test_dir / "backup.bak").write_text("备份文件")
    (test_dir / "cache.cache").write_text("缓存文件")

    # 创建空文件
    (test_dir / "empty1.txt").write_text("")
    (test_dir / "empty2.log").write_text("")

    # 创建大文件
    (test_dir / "large_file.txt").write_text("x" * (1024 * 1024))  # 1MB

    print("✅ 测试文件已创建")

    # 执行高级清理
    result = await agent.available_tools.execute(
        name="file_cleaner",
        tool_input={
            "path": str(test_dir),
            "cleanup_types": ["temp", "empty", "large"],
            "max_size_mb": 0.5,  # 500KB
            "dry_run": True
        }
    )

    print("高级清理结果:")
    print(result)

    await agent.cleanup()


async def example_workflow_integration():
    """工作流集成示例"""
    print("\n🔄 工作流集成示例")
    print("=" * 50)

    agent = await FileOrganizerAgent.create(
        target_path="./workflow_test",
        strategy="smart",
        backup_enabled=True,
        dry_run=True
    )

    # 完整的工作流程
    workflow_steps = [
        "1. 分析目录结构",
        "2. 检测重复文件",
        "3. 制定分类计划",
        "4. 执行文件移动",
        "5. 生成统计报告"
    ]

    print("执行完整工作流程:")
    for step in workflow_steps:
        print(f"  {step}")

    # 执行完整工作流
    result = await agent.run("""
    请执行完整的文件整理工作流：
    1. 分析当前目录的文件结构
    2. 检测并处理重复文件
    3. 制定智能分类计划
    4. 执行文件整理操作
    5. 生成详细的整理报告
    """)

    print("\n工作流执行结果:")
    print(result)

    await agent.cleanup()


async def main():
    """运行所有高级示例"""
    print("🚀 文件整理系统高级示例")
    print("=" * 60)

    try:
        await example_custom_classification()
        await example_batch_operations()
        await example_statistics_report()
        await example_advanced_cleaning()
        await example_workflow_integration()

        print("\n🎉 所有高级示例运行完成!")

    except Exception as e:
        print(f"❌ 高级示例运行失败: {str(e)}")
    finally:
        # 清理测试目录
        import shutil
        for test_dir in ["./advanced_test", "./batch_test", "./cleanup_test", "./workflow_test"]:
            if Path(test_dir).exists():
                shutil.rmtree(test_dir)
        print("🧹 测试目录已清理")


if __name__ == "__main__":
    asyncio.run(main())
