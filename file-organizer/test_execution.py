#!/usr/bin/env python3
"""
测试文件整理执行功能
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from file_organizer_agent import FileOrganizerAgent


async def test_execution():
    """测试执行功能"""
    print("🧪 测试文件整理执行功能")
    print("=" * 50)

    # 创建代理
    agent = await FileOrganizerAgent.create(
        target_path="C:/Users/Lenovo/Desktop/casual_feelings",
        strategy="smart",
        backup_enabled=True,
        dry_run=False
    )

    print("✅ 代理创建成功")

    # 测试分析目录
    print("\n📁 测试目录分析...")
    analysis_result = await agent.analyze_directory("C:/Users/Lenovo/Desktop/casual_feelings")

    if "error" in analysis_result:
        print(f"❌ 分析失败: {analysis_result['error']}")
        return
    else:
        print("✅ 目录分析成功")
        print(f"   文件数量: {analysis_result.get('total_files', 0)}")
        print(f"   目录数量: {analysis_result.get('total_directories', 0)}")
        print(f"   总大小: {analysis_result.get('total_size_mb', 0)} MB")

    # 测试创建计划
    print("\n📋 测试创建整理计划...")
    plan = await agent.create_organization_plan(analysis_result)

    if "error" in plan:
        print(f"❌ 创建计划失败: {plan['error']}")
        return
    else:
        print("✅ 整理计划创建成功")
        print(f"   策略: {plan.get('strategy', 'unknown')}")
        print(f"   目录数量: {len(plan.get('directories', {}))}")
        print(f"   文件移动数量: {len(plan.get('file_moves', []))}")

    # 测试执行整理
    print("\n🚀 测试执行整理...")
    result = await agent.execute_organization(plan)

    if "error" in result:
        print(f"❌ 执行失败: {result['error']}")
        return
    else:
        print("✅ 整理执行成功")
        print(f"   状态: {result.get('status', 'unknown')}")

    # 测试生成报告
    print("\n📊 测试生成报告...")
    report = await agent.generate_report(analysis_result, result)
    print("✅ 报告生成成功")
    print(f"   报告长度: {len(report)} 字符")

    # 清理资源
    await agent.cleanup()
    print("\n✅ 测试完成!")


if __name__ == "__main__":
    asyncio.run(test_execution())
