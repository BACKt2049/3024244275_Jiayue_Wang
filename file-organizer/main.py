"""
文件整理系统主程序
基于OpenManus架构的智能文件管理系统
"""

import argparse
import asyncio
import sys
from pathlib import Path

from file_organizer_agent import FileOrganizerAgent
from llm_strategy_selector import get_smart_strategy, explain_strategy
from ai_tool_caller import run_ai_file_organization
import logging

# 设置日志
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


async def main():
    """主程序入口"""
    parser = argparse.ArgumentParser(
        description="AI智能文件整理助手 - 基于大语言模型的智能文件管理系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
[AI] AI智能文件整理助手使用示例:

[对话] 交互式AI对话 :
  python main.py                                    # 启动AI助手，自然语言交互

[AI工具] AI工具调用模式 (最新):
  python main.py --strategy ai_tools                # AI直接调用工具完成整理
  python main.py --strategy ai_tools --target ~/Downloads  # 指定目录的AI工具调用
  python main.py --strategy ai_tools --prompt "整理我的工作文档"  # 描述需求的AI工具调用

[流程] AI工作流程:
  1. 自然语言理解 - AI理解您的需求
  2. 智能策略分析 - AI推荐最佳整理策略
  3. 工具调用决策 - AI决定调用哪些工具
  4. 智能工具执行 - AI直接调用工具完成整理
  5. 详细报告生成 - AI生成整理报告

[工具] AI工具调用功能:
  - 分析目录结构 - AI自动分析文件分布
  - 检测重复文件 - AI智能识别重复内容
  - 清理不必要文件 - AI清理临时和垃圾文件
  - 智能分类文件 - AI按类型、日期、用途分类
  - 移动和重命名 - AI智能移动和重命名文件
  - 生成统计报告 - AI生成详细整理报告
        """
    )

    parser.add_argument(
        "--target",
        type=str,
        help="[目录] 要整理的目标目录路径 (如: C:/Users/Downloads)"
    )

    parser.add_argument(
        "--strategy",
        choices=["smart", "by_type", "by_date", "by_size", "by_usage", "auto", "ai_tools"],
        default="auto",
        help="[策略] 整理策略 (默认: auto - AI智能选择, ai_tools - AI工具调用)"
    )

    parser.add_argument(
        "--backup",
        action="store_true",
        default=True,
        help="💾 创建备份 (默认: True) - 保护您的文件安全"
    )

    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="[警告] 不创建备份 - 跳过备份步骤"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="👀 预览模式 - 不实际执行操作，仅显示整理计划"
    )

    parser.add_argument(
        "--prompt",
        type=str,
        help="[对话] 直接指定整理任务描述 (如: '帮我整理照片')"
    )

    parser.add_argument(
        "--config",
        type=str,
        help="配置文件路径"
    )

    args = parser.parse_args()

    try:
        # 处理备份选项
        backup_enabled = args.backup and not args.no_backup

        # 在交互式模式下，目标路径可能从用户输入中提取
        # 如果用户指定了 --target，则使用指定的路径
        # 否则，在后续处理中从用户输入中提取路径

        # 创建文件整理代理
        agent = await FileOrganizerAgent.create(
            target_path=args.target,
            strategy=args.strategy,
            backup_enabled=backup_enabled,
            dry_run=args.dry_run
        )

        # 交互式AI对话界面
        print("[AI] AI智能文件整理助手")
        print("=" * 60)
        print("[提示] 我是您的AI文件整理助手，请告诉我您文件夹的路径")
        print("[示例] 例如：'帮我整理下载文件夹'、'按时间整理照片'、'清理大文件'")
        print("[功能] 支持功能：智能分类、重复检测、内容分析、个性化整理")
        print("=" * 60)

        # 获取用户输入
        if args.prompt:
            task_description = args.prompt
            print(f"[任务] 任务描述: {task_description}")
        else:
            # 交互式模式 - 支持从stdin读取输入
            print("\n[对话] 请描述您的文件整理需求和路径,(如:智能整理C:\\Users\\Lenovo\\Desktop\\casual_feelings)")
            print("[提示] 等待输入...")

            try:
                # 尝试从stdin读取输入
                if sys.stdin.isatty():
                    # 交互式终端
                    task_description = input().strip()
                else:
                    # 非交互式（如Web服务器调用）
                    task_description = sys.stdin.readline().strip()
            except Exception as e:
                print(f"[错误] 读取输入失败: {e}")
                return

            if not task_description:
                print("[错误] 未提供任务描述，程序退出")
                return

        # AI智能分析和策略选择
        print("\n[AI] AI正在分析您的需求...")
        print("[等待] 请稍候，正在调用大语言模型...")

        try:
            strategy_recommendation = await get_smart_strategy(task_description)
            selected_strategy = strategy_recommendation["recommended_strategy"]
            confidence = strategy_recommendation["confidence"]
            reasoning = strategy_recommendation["reasoning"]

            # 显示AI分析结果
            print("\n[AI] AI分析结果:")
            print("=" * 40)

            if strategy_recommendation.get("llm_analysis"):
                print("[成功] 使用大语言模型分析")
            else:
                print("[警告] 使用规则匹配分析")

            print(f"[策略] 推荐策略: {selected_strategy}")
            print(f"[置信度] 置信度: {confidence:.2f}")
            print(f"[理由] AI推荐理由: {reasoning}")

            # 显示备选策略
            if strategy_recommendation.get("alternative_strategies"):
                print("\n[备选] 备选策略:")
                for alt in strategy_recommendation["alternative_strategies"]:
                    print(f"   - {alt.get('name', alt.get('strategy', '未知'))} (置信度: {alt.get('confidence', 0):.2f})")

            # 智能决策
            if confidence >= 0.7:
                print(f"\n[成功] AI高置信度推荐，自动使用策略: {selected_strategy}")
                args.strategy = selected_strategy
            elif confidence >= 0.5:
                print(f"\n[询问] AI中等置信度推荐，询问用户确认...")
                confirm = input(f"是否使用AI推荐策略 '{selected_strategy}'? (y/n): ").strip().lower()
                if confirm in ['y', 'yes', '是', '']:
                    args.strategy = selected_strategy
                    print(f"[确认] 已确认使用策略: {selected_strategy}")
                else:
                    print("可用策略: smart, by_type, by_date, by_size, by_usage")
                    manual_strategy = input("请输入策略名称: ").strip()
                    if manual_strategy:
                        args.strategy = manual_strategy
            else:
                print(f"\n[警告] AI置信度较低，建议手动选择")
                print("可用策略: smart, by_type, by_date, by_size, by_usage")
                manual_strategy = input("请输入策略名称 (直接回车使用AI推荐): ").strip()
                if manual_strategy:
                    args.strategy = manual_strategy
                else:
                    args.strategy = selected_strategy

        except Exception as e:
            print(f"\n[错误] AI分析失败: {e}")
            print("[回退] 回退到默认策略: smart")
            args.strategy = "smart"

        # 显示AI分析结果和配置
        print(f"\n[完成] AI分析完成，准备执行整理任务:")
        print(f"   目标目录: {args.target or '当前目录'}")
        print(f"   整理策略: {args.strategy}")
        print(f"   创建备份: {'是' if backup_enabled else '否'}")
        print(f"   预览模式: {'是' if args.dry_run else '否'}")
        print(f"   任务描述: {task_description}")
        print("=" * 60)

        # 确认执行
        if not args.dry_run:
            confirm = input("\n[确认] 是否开始执行文件整理? (y/n): ").strip().lower()
            if confirm not in ['y', 'yes', '是', '']:
                print("[取消] 用户取消操作")
                return

        # AI执行文件整理任务
        print(f"\n[开始] 开始执行AI文件整理任务...")

        # 检查是否使用AI工具调用模式
        if args.strategy == "ai_tools":
            print("[AI工具] 使用AI工具调用模式 - AI将直接调用工具完成整理")
            try:
                result = await run_ai_file_organization(task_description, args.target)
                if result["success"]:
                    print("\n[完成] AI工具调用完成!")
                    print("=" * 60)
                    print("[结果] AI工具调用结果:")
                    print(f"   总工具调用数: {result['execution']['total_calls']}")
                    print(f"   成功调用数: {result['execution']['successful_calls']}")
                    print(f"   失败调用数: {result['execution']['failed_calls']}")
                    print("\n[报告] 最终报告:")
                    print(result["final_report"])
                    print("=" * 60)
                else:
                    print(f"\n[错误] AI工具调用失败: {result.get('error', '未知错误')}")
                return
            except Exception as e:
                print(f"\n[错误] AI工具调用异常: {e}")
                print("[回退] 回退到传统模式...")
                args.strategy = "smart"  # 回退到传统模式

        # 传统模式
        print("[分析] 正在分析文件...")
        agent = FileOrganizerAgent(
            target_path=args.target,
            strategy=args.strategy,
            backup_enabled=backup_enabled,
            dry_run=args.dry_run
        )

        try:
            # 执行AI驱动的文件整理
            result = await agent.run(task_description)

            print("\n[完成] AI文件整理完成!")
            print("=" * 60)
            print("[结果] 整理结果:")
            print(result)
            print("=" * 60)

            # 显示报告保存位置
            if "详细报告已保存到" in result:
                print("\n[报告] 报告文件位置:")
                print("   [目录] 报告目录: ./reports/")
                print("   [文本] 文本报告: file_organization_report_*.txt")
                print("   [数据] 数据文件: file_organization_data_*.json")
                print("   [提示] 您可以打开这些文件查看详细的整理报告")

            # 询问是否查看详细报告
            if not args.dry_run:
                show_details = input("\n[查看] 是否查看详细整理报告? (y/n): ").strip().lower()
                if show_details in ['y', 'yes', '是', '']:
                    print("\n[详细] 详细整理报告:")
                    print("-" * 40)
                    # 这里可以显示更详细的报告信息
                    print("[成功] 文件整理任务已成功完成")
                    print("[组织] 所有文件已按AI推荐策略重新组织")
                    print("[建议] 建议定期运行以保持文件整洁")

        except Exception as e:
            print(f"\n[错误] AI执行失败: {str(e)}")
            logger.error(f"AI文件整理失败: {str(e)}")
            return

    except KeyboardInterrupt:
        print("\n[中断] 用户中断操作")
        logger.warning("操作被用户中断")
    except Exception as e:
        print(f"\n[错误] 执行失败: {str(e)}")
        logger.error(f"文件整理失败: {str(e)}")
        sys.exit(1)
    finally:
        # 清理资源
        if 'agent' in locals():
            await agent.cleanup()


def show_help():
    """显示帮助信息"""
    help_text = """
[AI] AI智能文件整理助手

基于大语言模型的智能文件管理系统，支持自然语言交互：

[核心] AI核心能力:
  - 自然语言理解 - 用日常语言描述需求
  - 智能策略推荐 - AI自动选择最佳整理方式
  - 内容智能分析 - AI理解文件内容和用途
  - 个性化整理 - 基于AI的个性化整理方案

[功能] 支持功能:
  - 智能文件分类和整理
  - 重复文件检测和处理
  - 文件内容智能分析
  - 个性化整理建议
  - 智能整理报告生成

[使用] 使用方式:
  1. 直接运行: python main.py
  2. 用自然语言描述需求，如：
     - "帮我整理下载文件夹"
     - "按时间整理我的照片"
     - "清理大文件，释放空间"
     - "整理工作文档，按项目分类"

[流程] AI工作流程:
  1. 自然语言理解 - AI理解您的需求
  2. 智能策略分析 - AI推荐最佳整理策略
  3. 文件分析扫描 - AI分析目标目录文件
  4. 智能整理执行 - AI执行文件整理操作
  5. 详细报告生成 - AI生成整理报告

[策略] 整理策略 (AI自动选择):
  - auto     - AI智能选择（推荐）
  - smart    - 智能分类
  - by_type  - 按文件类型分类
  - by_date  - 按创建日期分类
  - by_size  - 按文件大小分类
  - by_usage - 按用途分类



[报告] 报告功能:
  python view_reports.py                            # 查看生成的报告
  [位置] 报告保存位置: ./reports/
  [文本] 文本报告: file_organization_report_*.txt
  [数据] 数据文件: file_organization_data_*.json
    """
    print(help_text)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        # 没有参数时显示帮助
        show_help()
        print("\n按 Enter 继续，或 Ctrl+C 退出...")
        try:
            input()
        except KeyboardInterrupt:
            sys.exit(0)

    # 运行主程序
    asyncio.run(main())
