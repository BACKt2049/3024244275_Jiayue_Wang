#!/usr/bin/env python3
"""
AI智能文件整理助手 - 快速启动脚本
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from file_organizer_agent import FileOrganizerAgent
from llm_strategy_selector import get_smart_strategy


async def quick_start():
    """快速启动AI文件整理"""
    print("🤖 AI智能文件整理助手")
    print("=" * 50)
    print("💡 请用自然语言描述您的文件整理需求")
    print("📝 例如：'帮我整理下载文件夹'、'按时间整理照片'")
    print("=" * 50)

    # 获取用户输入
    user_input = input("\n💬 请描述您的需求: ").strip()
    if not user_input:
        print("❌ 未提供需求描述，程序退出")
        return

    # 获取目标目录
    target_dir = input("📁 请输入目标目录路径 (直接回车使用当前目录): ").strip()
    if not target_dir:
        target_dir = "."

    print(f"\n🧠 AI正在分析您的需求...")
    print(f"📁 目标目录: {target_dir}")

    try:
        # AI分析
        strategy_result = await get_smart_strategy(user_input)
        print(f"\n🤖 AI分析结果:")
        print(f"   推荐策略: {strategy_result['recommended_strategy']}")
        print(f"   置信度: {strategy_result['confidence']:.2f}")
        print(f"   推荐理由: {strategy_result['reasoning']}")

        # 确认执行
        confirm = input(f"\n🤔 是否开始执行文件整理? (y/n): ").strip().lower()
        if confirm not in ['y', 'yes', '是', '']:
            print("❌ 用户取消操作")
            return

        # 创建代理并执行
        print(f"\n🚀 开始执行AI文件整理...")
        agent = await FileOrganizerAgent.create(
            target_path=target_dir,
            strategy=strategy_result['recommended_strategy'],
            backup_enabled=True,
            dry_run=False
        )

        result = await agent.run(user_input)

        print("\n🎉 AI文件整理完成!")
        print("=" * 50)
        print("📊 整理结果:")
        print(result)
        print("=" * 50)

        # 清理资源
        await agent.cleanup()

    except Exception as e:
        print(f"\n❌ 执行失败: {str(e)}")
        return


if __name__ == "__main__":
    try:
        asyncio.run(quick_start())
    except KeyboardInterrupt:
        print("\n👋 程序退出，感谢使用！")
    except Exception as e:
        print(f"\n❌ 程序异常: {str(e)}")
