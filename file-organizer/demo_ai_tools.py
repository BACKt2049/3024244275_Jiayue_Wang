#!/usr/bin/env python3
"""
AI工具调用功能演示
展示AI如何直接调用工具完成文件整理
"""

import asyncio
import logging
from pathlib import Path
from ai_tool_caller import AIToolCaller

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def demo_ai_tool_calling():
    """演示AI工具调用功能"""
    print("🤖 AI工具调用功能演示")
    print("=" * 60)

    # 演示用例
    demo_cases = [
        {
            "title": "📁 基础文件整理",
            "description": "AI分析目录并整理文件",
            "user_input": "帮我整理这个目录，按文件类型分类，删除重复文件",
            "target_path": None
        },
        {
            "title": "📸 照片整理",
            "description": "AI智能整理照片文件",
            "user_input": "整理我的照片，按拍摄日期分类，删除重复照片，清理模糊图片",
            "target_path": None
        },
        {
            "title": "💼 工作文档整理",
            "description": "AI整理工作文档",
            "user_input": "整理工作文档，按项目分类，清理临时文件，重命名不规范的文件",
            "target_path": None
        },
        {
            "title": "🎵 媒体文件整理",
            "description": "AI整理音乐和视频文件",
            "user_input": "整理我的音乐和视频文件，按类型和艺术家分类，删除重复文件",
            "target_path": None
        }
    ]

    async with AIToolCaller() as caller:
        for i, case in enumerate(demo_cases, 1):
            print(f"\n{i}. {case['title']}")
            print(f"   描述: {case['description']}")
            print(f"   用户需求: {case['user_input']}")
            print("-" * 50)

            try:
                # 1. AI分析需求
                print("🤖 AI分析用户需求...")
                plan_result = await caller.process_user_request(
                    case['user_input'],
                    case['target_path']
                )

                if plan_result["success"]:
                    plan = plan_result["plan"]
                    print("✅ AI分析成功!")
                    print(f"   推理: {plan.get('reasoning', '无')}")
                    print(f"   预期结果: {plan.get('expected_outcome', '无')}")

                    # 显示工具调用计划
                    tool_calls = plan.get('tool_calls', [])
                    print(f"\n🔧 AI制定的工具调用计划 ({len(tool_calls)} 个工具):")
                    for j, tool_call in enumerate(tool_calls, 1):
                        print(f"   {j}. {tool_call.get('tool_name', '未知工具')}")
                        print(f"      参数: {tool_call.get('parameters', {})}")
                        print(f"      原因: {tool_call.get('reason', '无')}")

                    # 2. 执行工具调用（模拟模式）
                    print(f"\n⚡ 执行AI工具调用计划...")
                    execution_result = await caller.execute_tool_calls(plan, case['target_path'])

                    if execution_result["success"]:
                        print("✅ 工具调用执行成功!")
                        print(f"   总调用数: {execution_result['total_calls']}")
                        print(f"   成功数: {execution_result['successful_calls']}")
                        print(f"   失败数: {execution_result['failed_calls']}")

                        # 显示执行结果
                        print(f"\n📊 工具调用结果:")
                        for result in execution_result['results']:
                            status = "✅" if result['success'] else "❌"
                            print(f"   {status} {result['tool_name']}: {result.get('reason', '无原因')}")
                            if not result['success']:
                                print(f"      错误: {result.get('error', '未知错误')}")
                    else:
                        print("❌ 工具调用执行失败")
                        print(f"错误: {execution_result.get('error', '未知错误')}")

                else:
                    print("❌ AI分析失败")
                    print(f"错误: {plan_result.get('error', '未知错误')}")

            except Exception as e:
                print(f"❌ 演示异常: {e}")
                logger.error(f"演示用例 {i} 异常: {e}")

            print("-" * 50)

    print("\n🎉 AI工具调用演示完成!")
    print("\n💡 关键特性:")
    print("   • AI自主决策 - AI根据需求自主选择工具")
    print("   • 智能工具链 - AI组合多个工具完成复杂任务")
    print("   • 上下文感知 - 工具间可以传递数据")
    print("   • 错误处理 - 工具失败时AI可以调整策略")
    print("   • 可扩展性 - 轻松添加新工具")


async def demo_tool_definitions():
    """演示工具定义"""
    print("\n🔧 可用工具定义")
    print("=" * 40)

    async with AIToolCaller() as caller:
        tools_desc = caller.get_tools_description()
        print("AI可以调用的工具:")
        print(tools_desc)


async def demo_simple_workflow():
    """演示简单工作流"""
    print("\n🚀 简单工作流演示")
    print("=" * 30)

    try:
        from ai_tool_caller import run_ai_file_organization

        print("运行AI文件整理工作流...")
        result = await run_ai_file_organization(
            "分析当前目录，检测重复文件，生成统计报告",
            None
        )

        if result["success"]:
            print("✅ 工作流执行成功!")
            print(f"用户输入: {result['user_input']}")
            print(f"目标路径: {result['target_path'] or '当前目录'}")
            print(f"工具调用数: {result['execution']['total_calls']}")
            print(f"成功调用数: {result['execution']['successful_calls']}")
            print(f"失败调用数: {result['execution']['failed_calls']}")
        else:
            print("❌ 工作流执行失败")
            print(f"错误: {result.get('error', '未知错误')}")

    except Exception as e:
        print(f"❌ 工作流演示异常: {e}")


async def main():
    """主演示函数"""
    print("🤖 AI工具调用功能演示")
    print("=" * 60)
    print("本演示展示AI如何直接调用工具完成文件整理任务")
    print("=" * 60)

    # 演示工具定义
    await demo_tool_definitions()

    # 演示AI工具调用
    await demo_ai_tool_calling()

    # 演示简单工作流
    await demo_simple_workflow()

    print("\n🎯 总结:")
    print("AI工具调用功能让AI能够:")
    print("1. 理解用户需求")
    print("2. 自主选择工具")
    print("3. 执行工具调用")
    print("4. 处理执行结果")
    print("5. 生成最终报告")
    print("\n这实现了真正的AI智能文件整理!")


if __name__ == "__main__":
    asyncio.run(main())
