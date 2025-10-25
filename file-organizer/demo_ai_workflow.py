#!/usr/bin/env python3
"""
AI文件整理完整工作流程演示
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from file_organizer_agent import FileOrganizerAgent
from llm_strategy_selector import get_smart_strategy


async def demo_ai_workflow():
    """演示AI文件整理完整工作流程"""
    print("🤖 AI智能文件整理助手 - 完整工作流程演示")
    print("=" * 70)

    # 模拟用户输入
    user_requests = [
        "帮我整理下载文件夹，里面有很多文档和图片",
        "按时间整理我的照片",
        "清理大文件，释放空间",
        "整理工作文档，按项目分类"
    ]

    for i, user_input in enumerate(user_requests, 1):
        print(f"\n📝 演示场景 {i}: {user_input}")
        print("=" * 50)

        # 1. AI分析用户需求
        print("🧠 步骤1: AI分析用户需求...")
        try:
            strategy_result = await get_smart_strategy(user_input)
            print(f"   ✅ AI推荐策略: {strategy_result['recommended_strategy']}")
            print(f"   📊 置信度: {strategy_result['confidence']:.2f}")
            print(f"   💡 推荐理由: {strategy_result['reasoning']}")
        except Exception as e:
            print(f"   ❌ AI分析失败: {e}")
            continue

        # 2. 创建AI代理
        print("\n🤖 步骤2: 创建AI文件整理代理...")
        try:
            agent = await FileOrganizerAgent.create(
                target_path="C:/Users/Lenovo/Desktop/casual_feelings",  # 使用您的目录
                strategy=strategy_result['recommended_strategy'],
                backup_enabled=True,
                dry_run=True  # 演示模式，不实际执行
            )
            print("   ✅ AI代理创建成功")
        except Exception as e:
            print(f"   ❌ 代理创建失败: {e}")
            continue

        # 3. 执行AI文件整理
        print("\n🚀 步骤3: 执行AI文件整理...")
        try:
            result = await agent.run(user_input)
            print("   ✅ AI文件整理执行完成")
            print(f"   📊 整理结果: {result[:200]}...")  # 显示前200个字符
        except Exception as e:
            print(f"   ❌ 执行失败: {e}")
            continue

        # 4. 清理资源
        print("\n🧹 步骤4: 清理资源...")
        await agent.cleanup()
        print("   ✅ 资源清理完成")

        print(f"\n✅ 场景 {i} 演示完成!")
        print("-" * 50)

    print("\n🎉 AI文件整理完整工作流程演示完成!")
    print("=" * 70)


async def interactive_demo():
    """交互式演示"""
    print("🤖 AI智能文件整理助手 - 交互式演示")
    print("=" * 70)
    print("💡 这是一个完整的AI文件整理演示")
    print("📝 请用自然语言描述您的文件整理需求")
    print("🔧 系统将展示从AI分析到执行的完整流程")
    print("=" * 70)

    while True:
        try:
            user_input = input("\n💬 请描述您的文件整理需求: ").strip()

            if user_input.lower() in ['quit', 'exit', '退出', 'q']:
                print("👋 演示结束，感谢使用！")
                break

            if not user_input:
                print("❌ 请输入有效的需求描述")
                continue

            print("\n🧠 AI正在分析您的需求...")

            # AI分析
            strategy_result = await get_smart_strategy(user_input)
            print(f"\n🤖 AI分析结果:")
            print(f"   推荐策略: {strategy_result['recommended_strategy']}")
            print(f"   置信度: {strategy_result['confidence']:.2f}")
            print(f"   推荐理由: {strategy_result['reasoning']}")

            # 创建代理
            print(f"\n🤖 创建AI文件整理代理...")
            agent = await FileOrganizerAgent.create(
                target_path="C:/Users/Lenovo/Desktop/casual_feelings",
                strategy=strategy_result['recommended_strategy'],
                backup_enabled=True,
                dry_run=True  # 演示模式
            )

            # 执行整理
            print(f"\n🚀 执行AI文件整理...")
            result = await agent.run(user_input)
            print(f"\n📊 整理结果:")
            print(result)

            # 清理
            await agent.cleanup()
            print("\n✅ 演示完成!")

        except KeyboardInterrupt:
            print("\n👋 演示结束，感谢使用！")
            break
        except Exception as e:
            print(f"❌ 演示失败: {e}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        asyncio.run(interactive_demo())
    else:
        asyncio.run(demo_ai_workflow())
