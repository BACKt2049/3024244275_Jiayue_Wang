#!/usr/bin/env python3
"""
真实目录AI工具调用测试
让用户输入真实目录路径进行测试
"""

import asyncio
import logging
from pathlib import Path
from ai_tool_caller import AIToolCaller

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_real_directory():
    """测试真实目录的AI工具调用"""
    print("🧪 真实目录AI工具调用测试")
    print("=" * 50)

    # 获取用户输入
    print("请输入要测试的目录路径:")
    print("(可以直接输入路径，或按回车使用当前目录)")

    target_path = input("目录路径: ").strip()
    if not target_path:
        target_path = "."
        print(f"使用当前目录: {Path(target_path).absolute()}")

    # 验证目录是否存在
    target_dir = Path(target_path)
    if not target_dir.exists():
        print(f"❌ 目录不存在: {target_path}")
        return

    if not target_dir.is_dir():
        print(f"❌ 不是目录: {target_path}")
        return

    print(f"✅ 目录验证通过: {target_dir.absolute()}")

    # 获取用户需求
    print("\n请描述您希望如何整理这个目录:")
    print("例如: '按文件类型分类', '按日期整理照片', '清理重复文件' 等")

    user_input = input("整理需求: ").strip()
    if not user_input:
        user_input = "整理这个目录，按文件类型分类"
        print(f"使用默认需求: {user_input}")

    print(f"\n📋 测试配置:")
    print(f"   目录: {target_dir.absolute()}")
    print(f"   需求: {user_input}")
    print("-" * 50)

    # 确认执行
    confirm = input("\n是否开始测试? (y/n): ").strip().lower()
    if confirm not in ['y', 'yes', '是', '']:
        print("❌ 用户取消测试")
        return

    # 执行AI工具调用测试
    try:
        async with AIToolCaller() as caller:
            print("\n🤖 开始AI工具调用测试...")

            # 1. AI分析需求
            print("📝 步骤1: AI分析用户需求...")
            plan_result = await caller.process_user_request(user_input, str(target_path))

            if not plan_result["success"]:
                print(f"❌ AI分析失败: {plan_result.get('error', '未知错误')}")
                return

            plan = plan_result["plan"]
            print("✅ AI分析成功!")
            print(f"   推理: {plan.get('reasoning', '无')}")
            print(f"   预期结果: {plan.get('expected_outcome', '无')}")

            # 显示工具调用计划
            tool_calls = plan.get('tool_calls', [])
            print(f"\n🔧 步骤2: AI制定的工具调用计划 ({len(tool_calls)} 个工具):")
            for i, tool_call in enumerate(tool_calls, 1):
                print(f"   {i}. {tool_call.get('tool_name', '未知工具')}")
                print(f"      参数: {tool_call.get('parameters', {})}")
                print(f"      原因: {tool_call.get('reason', '无')}")

            # 确认是否执行工具调用
            execute_confirm = input(f"\n是否执行这 {len(tool_calls)} 个工具调用? (y/n): ").strip().lower()
            if execute_confirm not in ['y', 'yes', '是', '']:
                print("❌ 用户取消工具调用执行")
                print("✅ AI分析完成，工具调用计划已生成")
                return

            # 2. 执行工具调用
            print(f"\n⚡ 步骤3: 执行AI工具调用计划...")
            execution_result = await caller.execute_tool_calls(plan, str(target_path))

            if execution_result["success"]:
                print("✅ 工具调用执行成功!")
                print(f"   总调用数: {execution_result['total_calls']}")
                print(f"   成功数: {execution_result['successful_calls']}")
                print(f"   失败数: {execution_result['failed_calls']}")

                # 显示执行结果
                print(f"\n📊 工具调用结果详情:")
                for result in execution_result['results']:
                    status = "✅" if result['success'] else "❌"
                    print(f"   {status} {result['tool_name']}: {result.get('reason', '无原因')}")
                    if not result['success']:
                        print(f"      错误: {result.get('error', '未知错误')}")

                # 3. 生成最终报告
                print(f"\n📄 步骤4: 生成最终报告...")
                final_report = await caller._generate_final_report(
                    user_input, plan_result, execution_result, str(target_path)
                )

                print("✅ 最终报告生成完成!")
                print("\n📋 最终报告:")
                print("=" * 60)
                print(final_report)
                print("=" * 60)

            else:
                print("❌ 工具调用执行失败")
                print(f"错误: {execution_result.get('error', '未知错误')}")

    except Exception as e:
        print(f"❌ 测试异常: {e}")
        logger.error(f"测试异常: {e}")


async def main():
    """主函数"""
    print("🧪 真实目录AI工具调用测试")
    print("=" * 60)
    print("本测试将使用真实的目录路径进行AI工具调用测试")
    print("=" * 60)

    await test_real_directory()

    print("\n🎉 测试完成!")
    print("\n💡 提示:")
    print("   • 如果测试成功，说明AI工具调用功能正常工作")
    print("   • 如果测试失败，请检查配置文件和网络连接")
    print("   • 可以多次运行测试不同的目录和需求")


if __name__ == "__main__":
    asyncio.run(main())
