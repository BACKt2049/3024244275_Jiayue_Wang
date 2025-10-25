#!/usr/bin/env python3
"""
测试AI工具调用功能
验证AI能否正确调用工具完成文件整理
"""

import asyncio
import logging
from pathlib import Path
from ai_tool_caller import AIToolCaller

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_ai_tool_calling():
    """测试AI工具调用功能"""
    print("🧪 测试AI工具调用功能")
    print("=" * 50)

    # 获取用户输入
    print("请选择测试模式:")
    print("1. 使用真实目录测试")
    print("2. 使用模拟数据测试")

    choice = input("请选择 (1/2): ").strip()

    if choice == "1":
        # 真实目录测试
        target_path = input("请输入要测试的目录路径: ").strip()
        if not target_path:
            print("❌ 未输入目录路径，使用当前目录")
            target_path = "."

        user_input = input("请描述您希望如何整理这个目录: ").strip()
        if not user_input:
            user_input = "整理这个目录，按文件类型分类"

        test_cases = [
            {
                "name": "用户自定义测试",
                "user_input": user_input,
                "target_path": target_path
            }
        ]
    else:
        # 模拟数据测试
        print("使用模拟数据进行测试...")
        test_cases = [
            {
                "name": "基础文件整理",
                "user_input": "整理我的下载文件夹，按文件类型分类",
                "target_path": None
            },
            {
                "name": "照片整理",
                "user_input": "整理我的照片，按日期分类，删除重复照片",
                "target_path": None
            },
            {
                "name": "工作文档整理",
                "user_input": "整理工作文档，按项目分类，清理临时文件",
                "target_path": None
            }
        ]

    async with AIToolCaller() as caller:
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n📋 测试用例 {i}: {test_case['name']}")
            print(f"用户输入: {test_case['user_input']}")
            print(f"目标路径: {test_case['target_path'] or '未指定'}")
            print("-" * 40)

            try:
                # 1. 测试AI分析需求
                print("🤖 AI分析需求...")
                plan_result = await caller.process_user_request(
                    test_case['user_input'],
                    test_case['target_path']
                )

                if plan_result["success"]:
                    print("✅ AI分析成功")
                    print(f"推理过程: {plan_result['plan'].get('reasoning', '无')}")
                    print(f"计划工具调用数: {len(plan_result['plan'].get('tool_calls', []))}")

                    # 显示工具调用计划
                    for j, tool_call in enumerate(plan_result['plan'].get('tool_calls', []), 1):
                        print(f"  {j}. {tool_call.get('tool_name', '未知')} - {tool_call.get('reason', '无原因')}")

                    # 2. 测试工具调用执行（模拟模式）
                    print("\n🔧 模拟执行工具调用...")
                    execution_result = await caller.execute_tool_calls(
                        plan_result['plan'],
                        test_case['target_path']
                    )

                    if execution_result["success"]:
                        print("✅ 工具调用执行成功")
                        print(f"总调用数: {execution_result['total_calls']}")
                        print(f"成功数: {execution_result['successful_calls']}")
                        print(f"失败数: {execution_result['failed_calls']}")
                    else:
                        print("❌ 工具调用执行失败")
                        print(f"错误: {execution_result.get('error', '未知错误')}")

                else:
                    print("❌ AI分析失败")
                    print(f"错误: {plan_result.get('error', '未知错误')}")

            except Exception as e:
                print(f"❌ 测试异常: {e}")
                logger.error(f"测试用例 {i} 异常: {e}")

            print("-" * 40)

    print("\n🎉 AI工具调用测试完成!")


async def test_tool_definitions():
    """测试工具定义"""
    print("\n🔧 测试工具定义")
    print("=" * 30)

    async with AIToolCaller() as caller:
        tools_desc = caller.get_tools_description()
        print("可用工具描述:")
        print(tools_desc[:500] + "..." if len(tools_desc) > 500 else tools_desc)


async def test_simple_workflow():
    """测试简单工作流"""
    print("\n🚀 测试简单工作流")
    print("=" * 30)

    try:
        from ai_tool_caller import run_ai_file_organization

        result = await run_ai_file_organization(
            "分析当前目录的文件结构",
            None  # 使用当前目录
        )

        if result["success"]:
            print("✅ 简单工作流测试成功")
            print(f"用户输入: {result['user_input']}")
            print(f"目标路径: {result['target_path']}")
            print(f"执行结果: {result['execution']['total_calls']} 个工具调用")
        else:
            print("❌ 简单工作流测试失败")
            print(f"错误: {result.get('error', '未知错误')}")

    except Exception as e:
        print(f"❌ 简单工作流测试异常: {e}")


async def main():
    """主测试函数"""
    print("🧪 AI工具调用功能测试")
    print("=" * 60)

    print("请选择测试内容:")
    print("1. 完整测试 (工具定义 + AI工具调用 + 简单工作流)")
    print("2. 仅测试AI工具调用")
    print("3. 仅测试工具定义")
    print("4. 仅测试简单工作流")

    choice = input("请选择 (1-4): ").strip()

    if choice == "1":
        # 完整测试
        await test_tool_definitions()
        await test_ai_tool_calling()
        await test_simple_workflow()
    elif choice == "2":
        # 仅测试AI工具调用
        await test_ai_tool_calling()
    elif choice == "3":
        # 仅测试工具定义
        await test_tool_definitions()
    elif choice == "4":
        # 仅测试简单工作流
        await test_simple_workflow()
    else:
        print("❌ 无效选择，执行完整测试")
        await test_tool_definitions()
        await test_ai_tool_calling()
        await test_simple_workflow()

    print("\n✅ 测试完成!")


if __name__ == "__main__":
    asyncio.run(main())
