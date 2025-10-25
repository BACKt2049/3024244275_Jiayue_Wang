#!/usr/bin/env python3
"""
测试理想的AI工作流程
按照 test_execution.py 的理想调用流程进行测试
"""

import asyncio
import logging
from pathlib import Path
from ai_tool_caller import AIToolCaller

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_ideal_workflow():
    """测试理想的AI工作流程"""
    print("🧪 测试理想的AI工作流程")
    print("=" * 50)

    # 获取用户输入
    target_path = input("请输入要测试的目录路径 (回车使用默认): ").strip()
    if not target_path:
        target_path = "C:/Users/Lenovo/Desktop/casual_feelings"

    user_input = input("请描述整理需求 (回车使用默认): ").strip()
    if not user_input:
        user_input = "智能整理，按文件类型分类"

    print(f"\n📋 测试配置:")
    print(f"   目录: {Path(target_path).absolute()}")
    print(f"   需求: {user_input}")
    print("-" * 50)

    try:
        async with AIToolCaller() as caller:
            print("\n🤖 开始AI智能文件整理工作流")
            print("=" * 50)

            # 运行完整的AI工作流
            result = await caller.run_ai_workflow(user_input, target_path)

            if result["success"]:
                print("\n🎉 AI工作流执行成功!")
                print("=" * 50)

                # 显示工作流摘要
                summary = result.get("workflow_summary", {})
                print("📊 工作流摘要:")
                print(f"   分析文件数: {summary.get('files_analyzed', 0)}")
                print(f"   创建目录数: {len(summary.get('directories_created', {}))}")
                print(f"   移动文件数: {summary.get('files_moved', 0)}")
                print(f"   执行状态: {summary.get('status', 'unknown')}")

                # 显示详细结果
                print(f"\n📁 分析结果:")
                analysis = result.get("analysis_result", {})
                print(f"   总文件数: {analysis.get('total_files', 0)}")
                print(f"   总目录数: {analysis.get('total_directories', 0)}")
                print(f"   总大小: {analysis.get('total_size_mb', 0)} MB")

                print(f"\n📋 计划结果:")
                plan = result.get("plan_result", {})
                print(f"   策略: {plan.get('strategy', 'unknown')}")
                print(f"   目录数量: {len(plan.get('directories', {}))}")
                print(f"   文件移动数量: {len(plan.get('file_moves', []))}")

                print(f"\n🚀 执行结果:")
                execution = result.get("execution_result", {})
                print(f"   状态: {execution.get('status', 'unknown')}")
                print(f"   移动文件数: {execution.get('files_moved', 0)}")
                print(f"   创建目录数: {execution.get('directories_created', 0)}")

                # 显示最终报告
                final_report = result.get("final_report", "")
                if final_report:
                    print(f"\n📄 最终报告:")
                    print("=" * 60)
                    print(final_report)
                    print("=" * 60)

                # 检查报告文件
                print(f"\n📁 检查报告文件...")
                reports_dir = Path("reports")
                if reports_dir.exists():
                    report_files = list(reports_dir.glob("ai_tool_call_report_*.txt"))
                    if report_files:
                        latest_report = max(report_files, key=lambda x: x.stat().st_mtime)
                        print(f"✅ 报告文件已生成: {latest_report.name}")
                        print(f"   文件大小: {latest_report.stat().st_size} 字节")
                    else:
                        print("❌ 未找到报告文件")
                else:
                    print("❌ 报告目录不存在")

            else:
                print("❌ AI工作流执行失败")
                print(f"错误: {result.get('error', '未知错误')}")

    except Exception as e:
        print(f"❌ 测试异常: {e}")
        logger.error(f"测试异常: {e}")


async def test_step_by_step():
    """逐步测试每个步骤"""
    print("\n🔧 逐步测试每个步骤")
    print("=" * 40)

    target_path = input("请输入要测试的目录路径: ").strip()
    if not target_path:
        target_path = "C:/Users/Lenovo/Desktop/casual_feelings"

    user_input = input("请描述整理需求: ").strip()
    if not user_input:
        user_input = "智能整理，按文件类型分类"

    try:
        async with AIToolCaller() as caller:
            # 步骤1: 分析目录
            print("\n📁 步骤1: 测试目录分析...")
            analysis_result = await caller._ai_analyze_directory(target_path)
            if analysis_result.get("success"):
                print("✅ 目录分析成功")
                data = analysis_result["data"]
                print(f"   文件数: {data.get('total_files', 0)}")
                print(f"   目录数: {data.get('total_directories', 0)}")
                print(f"   大小: {data.get('total_size_mb', 0)} MB")
            else:
                print(f"❌ 目录分析失败: {analysis_result.get('error')}")
                return

            # 步骤2: 创建计划
            print("\n📋 步骤2: 测试创建计划...")
            plan_result = await caller._ai_create_organization_plan(analysis_result["data"], user_input)
            if plan_result.get("success"):
                print("✅ 计划创建成功")
                data = plan_result["data"]
                print(f"   策略: {data.get('strategy', 'unknown')}")
                print(f"   目录数: {len(data.get('directories', {}))}")
                print(f"   移动数: {len(data.get('file_moves', []))}")
            else:
                print(f"❌ 计划创建失败: {plan_result.get('error')}")
                return

            # 步骤3: 执行整理
            print("\n🚀 步骤3: 测试执行整理...")
            execution_result = await caller._ai_execute_organization(plan_result["data"])
            if execution_result.get("success"):
                print("✅ 整理执行成功")
                data = execution_result["data"]
                print(f"   状态: {data.get('status', 'unknown')}")
                print(f"   移动文件数: {data.get('files_moved', 0)}")
            else:
                print(f"❌ 整理执行失败: {execution_result.get('error')}")
                return

            # 步骤4: 生成报告
            print("\n📊 步骤4: 测试生成报告...")
            report_result = await caller._ai_generate_report(
                analysis_result["data"],
                execution_result["data"],
                target_path
            )
            if report_result.get("success"):
                print("✅ 报告生成成功")
                print(f"   报告长度: {len(report_result.get('data', ''))} 字符")
                if "report_file" in report_result:
                    print(f"   报告文件: {report_result['report_file']}")
            else:
                print(f"❌ 报告生成失败: {report_result.get('error')}")

            print("\n✅ 逐步测试完成!")

    except Exception as e:
        print(f"❌ 逐步测试异常: {e}")
        logger.error(f"逐步测试异常: {e}")


async def main():
    """主测试函数"""
    print("🧪 理想AI工作流程测试")
    print("=" * 60)
    print("本测试按照理想的调用流程进行AI文件整理")
    print("=" * 60)

    print("请选择测试模式:")
    print("1. 完整工作流测试")
    print("2. 逐步测试")
    print("3. 两种都测试")

    choice = input("请选择 (1-3): ").strip()

    if choice == "1":
        await test_ideal_workflow()
    elif choice == "2":
        await test_step_by_step()
    elif choice == "3":
        await test_ideal_workflow()
        await test_step_by_step()
    else:
        print("❌ 无效选择，执行完整工作流测试")
        await test_ideal_workflow()

    print("\n🎉 测试完成!")
    print("\n💡 提示:")
    print("   • 如果测试成功，说明AI工作流程按照理想模式执行")
    print("   • 报告文件保存在 ./reports/ 目录下")
    print("   • 可以使用 python view_reports.py 查看所有报告")


if __name__ == "__main__":
    asyncio.run(main())
