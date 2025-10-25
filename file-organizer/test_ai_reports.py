#!/usr/bin/env python3
"""
测试AI工具调用报告生成功能
验证报告是否正确生成和保存
"""

import asyncio
import logging
from pathlib import Path
from ai_tool_caller import AIToolCaller

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_ai_report_generation():
    """测试AI报告生成功能"""
    print("🧪 测试AI工具调用报告生成")
    print("=" * 50)

    # 获取用户输入
    target_path = input("请输入要测试的目录路径 (回车使用当前目录): ").strip()
    if not target_path:
        target_path = "."

    user_input = input("请描述整理需求 (回车使用默认): ").strip()
    if not user_input:
        user_input = "智能整理，生成详细报告"

    print(f"\n📋 测试配置:")
    print(f"   目录: {Path(target_path).absolute()}")
    print(f"   需求: {user_input}")
    print("-" * 50)

    try:
        async with AIToolCaller() as caller:
            print("\n🤖 开始AI工具调用测试...")

            # 运行完整的AI工作流
            result = await caller.run_ai_workflow(user_input, target_path)

            if result["success"]:
                print("✅ AI工作流执行成功!")
                print(f"   用户输入: {result['user_input']}")
                print(f"   目标路径: {result['target_path']}")
                print(f"   工具调用数: {result['execution']['total_calls']}")
                print(f"   成功调用数: {result['execution']['successful_calls']}")
                print(f"   失败调用数: {result['execution']['failed_calls']}")

                # 检查报告生成
                print(f"\n📄 检查报告生成...")
                reports_dir = Path("reports")
                if reports_dir.exists():
                    report_files = list(reports_dir.glob("ai_tool_call_report_*.txt"))
                    data_files = list(reports_dir.glob("ai_tool_call_data_*.json"))

                    print(f"✅ 报告文件生成成功!")
                    print(f"   报告文件数: {len(report_files)}")
                    print(f"   数据文件数: {len(data_files)}")

                    if report_files:
                        latest_report = max(report_files, key=lambda x: x.stat().st_mtime)
                        print(f"   最新报告: {latest_report.name}")

                        # 显示报告内容预览
                        with open(latest_report, 'r', encoding='utf-8') as f:
                            content = f.read()
                            print(f"\n📋 报告内容预览 (前500字符):")
                            print("-" * 40)
                            print(content[:500])
                            if len(content) > 500:
                                print("...")
                            print("-" * 40)

                    if data_files:
                        latest_data = max(data_files, key=lambda x: x.stat().st_mtime)
                        print(f"   最新数据: {latest_data.name}")

                        # 显示数据内容预览
                        import json
                        with open(latest_data, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            print(f"\n📊 数据内容预览:")
                            print(f"   时间戳: {data.get('timestamp', '未知')}")
                            print(f"   目标路径: {data.get('target_path', '未知')}")
                            print(f"   分析结果: {'有' if data.get('analysis_result') else '无'}")
                            print(f"   整理结果: {'有' if data.get('organization_result') else '无'}")
                            print(f"   报告内容: {'有' if data.get('report_content') else '无'}")
                else:
                    print("❌ 报告目录不存在")

                # 显示最终报告
                print(f"\n📋 最终报告:")
                print("=" * 60)
                print(result["final_report"])
                print("=" * 60)

            else:
                print("❌ AI工作流执行失败")
                print(f"错误: {result.get('error', '未知错误')}")

    except Exception as e:
        print(f"❌ 测试异常: {e}")
        logger.error(f"测试异常: {e}")


async def test_report_viewer():
    """测试报告查看器"""
    print("\n🔍 测试报告查看器")
    print("=" * 30)

    reports_dir = Path("reports")
    if not reports_dir.exists():
        print("❌ 报告目录不存在，请先运行AI工具调用测试")
        return

    report_files = list(reports_dir.glob("ai_tool_call_report_*.txt"))
    if not report_files:
        print("❌ 没有找到AI工具调用报告文件")
        return

    print(f"✅ 找到 {len(report_files)} 个AI工具调用报告文件")

    # 显示最新的报告
    latest_report = max(report_files, key=lambda x: x.stat().st_mtime)
    print(f"📄 最新报告: {latest_report.name}")
    print(f"📅 修改时间: {latest_report.stat().st_mtime}")
    print(f"💾 文件大小: {latest_report.stat().st_size} 字节")

    # 显示报告内容
    with open(latest_report, 'r', encoding='utf-8') as f:
        content = f.read()
        print(f"\n📋 报告内容:")
        print("-" * 40)
        print(content)
        print("-" * 40)


async def main():
    """主测试函数"""
    print("🧪 AI工具调用报告生成测试")
    print("=" * 60)
    print("本测试验证AI工具调用是否正确生成报告文件")
    print("=" * 60)

    # 测试报告生成
    await test_ai_report_generation()

    # 测试报告查看
    await test_report_viewer()

    print("\n🎉 测试完成!")
    print("\n💡 提示:")
    print("   • 如果测试成功，说明AI工具调用和报告生成功能正常")
    print("   • 报告文件保存在 ./reports/ 目录下")
    print("   • 可以使用 python view_reports.py 查看所有报告")


if __name__ == "__main__":
    asyncio.run(main())
