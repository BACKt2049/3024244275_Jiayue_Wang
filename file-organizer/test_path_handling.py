#!/usr/bin/env python3
"""
测试路径处理功能
验证文件整理是否在正确的目录内进行
"""

import asyncio
import logging
from pathlib import Path
from ai_tool_caller import AIToolCaller

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_path_handling():
    """测试路径处理功能"""
    print("🧪 测试路径处理功能")
    print("=" * 50)

    # 获取用户输入
    target_path = input("请输入要测试的目录路径: ").strip()
    if not target_path:
        target_path = "C:/Users/Lenovo/Desktop/casual_feelings"

    user_input = input("请描述整理需求: ").strip()
    if not user_input:
        user_input = "按文件类型分类整理"

    print(f"\n📋 测试配置:")
    print(f"   目标目录: {Path(target_path).absolute()}")
    print(f"   整理需求: {user_input}")
    print("-" * 50)

    # 检查目标目录
    target_dir = Path(target_path)
    if not target_dir.exists():
        print(f"❌ 目标目录不存在: {target_path}")
        return

    print(f"✅ 目标目录验证通过: {target_dir.absolute()}")

    # 显示整理前的目录结构
    print(f"\n📁 整理前的目录结构:")
    print(f"   目标目录: {target_dir.absolute()}")
    print(f"   子目录数: {len([d for d in target_dir.iterdir() if d.is_dir()])}")
    print(f"   文件数: {len([f for f in target_dir.iterdir() if f.is_file()])}")

    try:
        async with AIToolCaller() as caller:
            print(f"\n🤖 开始AI文件整理...")

            # 运行AI工作流
            result = await caller.run_ai_workflow(user_input, target_path)

            if result["success"]:
                print("✅ AI文件整理成功!")

                # 检查整理后的目录结构
                print(f"\n📁 整理后的目录结构:")
                print(f"   目标目录: {target_dir.absolute()}")

                # 列出所有子目录
                subdirs = [d for d in target_dir.iterdir() if d.is_dir()]
                print(f"   子目录数: {len(subdirs)}")
                for subdir in subdirs:
                    file_count = len([f for f in subdir.iterdir() if f.is_file()])
                    print(f"     - {subdir.name}: {file_count} 个文件")

                # 检查报告文件
                reports_dir = target_dir / "reports"
                if reports_dir.exists():
                    report_files = list(reports_dir.glob("ai_tool_call_report_*.txt"))
                    if report_files:
                        latest_report = max(report_files, key=lambda x: x.stat().st_mtime)
                        print(f"\n📄 报告文件已生成:")
                        print(f"   位置: {latest_report.absolute()}")
                        print(f"   大小: {latest_report.stat().st_size} 字节")
                    else:
                        print(f"\n❌ 未找到报告文件")
                else:
                    print(f"\n❌ 报告目录不存在")

                # 检查备份文件
                backup_dirs = [d for d in target_dir.iterdir() if d.is_dir() and d.name.startswith("backup_")]
                if backup_dirs:
                    print(f"\n💾 备份文件已创建:")
                    for backup_dir in backup_dirs:
                        backup_files = len([f for f in backup_dir.iterdir() if f.is_file()])
                        print(f"   位置: {backup_dir.absolute()}")
                        print(f"   文件数: {backup_files}")
                else:
                    print(f"\n💾 未找到备份文件")

                # 显示工作流摘要
                summary = result.get("workflow_summary", {})
                print(f"\n📊 工作流摘要:")
                print(f"   分析文件数: {summary.get('files_analyzed', 0)}")
                print(f"   移动文件数: {summary.get('files_moved', 0)}")
                print(f"   执行状态: {summary.get('status', 'unknown')}")

            else:
                print("❌ AI文件整理失败")
                print(f"错误: {result.get('error', '未知错误')}")

    except Exception as e:
        print(f"❌ 测试异常: {e}")
        logger.error(f"测试异常: {e}")


async def test_path_validation():
    """测试路径验证功能"""
    print("\n🔍 测试路径验证功能")
    print("=" * 40)

    test_cases = [
        {
            "name": "绝对路径测试",
            "path": "C:/Users/Lenovo/Desktop/casual_feelings",
            "expected": "应该在被整理目录内操作"
        },
        {
            "name": "相对路径测试",
            "path": "./test_folder",
            "expected": "应该在当前目录的test_folder内操作"
        },
        {
            "name": "不存在的路径测试",
            "path": "C:/non_existent_folder",
            "expected": "应该报错"
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}")
        print(f"   路径: {test_case['path']}")
        print(f"   期望: {test_case['expected']}")

        try:
            target_dir = Path(test_case['path'])
            if target_dir.exists():
                print(f"   ✅ 路径存在: {target_dir.absolute()}")
            else:
                print(f"   ❌ 路径不存在: {target_dir.absolute()}")
        except Exception as e:
            print(f"   ❌ 路径验证失败: {e}")


async def main():
    """主测试函数"""
    print("🧪 路径处理功能测试")
    print("=" * 60)
    print("本测试验证文件整理是否在正确的目录内进行")
    print("=" * 60)

    # 测试路径验证
    await test_path_validation()

    # 测试路径处理
    await test_path_handling()

    print("\n🎉 测试完成!")
    print("\n💡 提示:")
    print("   • 文件整理应该在目标目录内进行")
    print("   • 报告文件应该保存在目标目录/reports/下")
    print("   • 备份文件应该保存在目标目录/backup_*/下")
    print("   • 不应该在项目工作目录下创建文件")


if __name__ == "__main__":
    asyncio.run(main())
