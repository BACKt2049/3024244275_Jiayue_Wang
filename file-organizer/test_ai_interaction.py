#!/usr/bin/env python3
"""
测试AI交互功能
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from llm_strategy_selector import get_smart_strategy


async def test_ai_interaction():
    """测试AI交互功能"""
    print("🤖 AI智能文件整理助手 - 交互测试")
    print("=" * 60)

    # 测试用例
    test_cases = [
        "帮我整理下载文件夹",
        "按时间整理我的照片",
        "清理大文件，释放空间",
        "整理工作文档，按项目分类",
        "整理我的音乐和视频文件",
        "按文件类型整理文件",
        "智能整理我的文件"
    ]

    for i, test_input in enumerate(test_cases, 1):
        print(f"\n📝 测试用例 {i}: {test_input}")
        print("-" * 50)

        try:
            # 调用AI分析
            result = await get_smart_strategy(test_input)

            print(f"🤖 AI分析结果:")
            print(f"   推荐策略: {result['recommended_strategy']}")
            print(f"   置信度: {result['confidence']:.2f}")
            print(f"   推荐理由: {result['reasoning']}")

            if result.get("llm_analysis"):
                print("   ✅ 使用大语言模型分析")
            else:
                print("   ⚠️ 使用规则匹配分析")

            if result.get("alternative_strategies"):
                print("   🔄 备选策略:")
                for alt in result["alternative_strategies"]:
                    print(f"      • {alt.get('name', alt.get('strategy', '未知'))} (置信度: {alt.get('confidence', 0):.2f})")

        except Exception as e:
            print(f"❌ 测试失败: {e}")

    print("\n✅ AI交互测试完成!")


async def interactive_test():
    """交互式测试"""
    print("🤖 AI智能文件整理助手 - 交互式测试")
    print("=" * 60)
    print("💡 请用自然语言描述您的文件整理需求")
    print("📝 例如：'帮我整理下载文件夹'、'按时间整理照片'")
    print("输入 'quit' 退出测试")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n💬 请描述您的需求: ").strip()

            if user_input.lower() in ['quit', 'exit', '退出', 'q']:
                print("👋 测试结束，感谢使用！")
                break

            if not user_input:
                print("❌ 请输入有效的需求描述")
                continue

            print("\n🧠 AI正在分析您的需求...")
            result = await get_smart_strategy(user_input)

            print(f"\n🤖 AI分析结果:")
            print(f"   推荐策略: {result['recommended_strategy']}")
            print(f"   置信度: {result['confidence']:.2f}")
            print(f"   推荐理由: {result['reasoning']}")

            if result.get("llm_analysis"):
                print("   ✅ 使用大语言模型分析")
            else:
                print("   ⚠️ 使用规则匹配分析")

            if result.get("alternative_strategies"):
                print("   🔄 备选策略:")
                for alt in result["alternative_strategies"]:
                    print(f"      • {alt.get('name', alt.get('strategy', '未知'))} (置信度: {alt.get('confidence', 0):.2f})")

        except KeyboardInterrupt:
            print("\n👋 测试结束，感谢使用！")
            break
        except Exception as e:
            print(f"❌ 分析失败: {e}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        asyncio.run(interactive_test())
    else:
        asyncio.run(test_ai_interaction())
