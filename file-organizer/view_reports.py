#!/usr/bin/env python3
"""
查看文件整理报告
"""

import os
import json
from pathlib import Path
from datetime import datetime


def list_reports():
    """列出所有报告文件"""
    reports_dir = Path("reports")
    if not reports_dir.exists():
        print("❌ 报告目录不存在，请先运行文件整理")
        return []

    # 获取所有报告文件
    txt_reports = list(reports_dir.glob("file_organization_report_*.txt"))
    json_reports = list(reports_dir.glob("file_organization_data_*.json"))

    # 获取AI工具调用报告文件
    ai_txt_reports = list(reports_dir.glob("ai_tool_call_report_*.txt"))
    ai_json_reports = list(reports_dir.glob("ai_tool_call_data_*.json"))

    # 合并所有报告
    txt_reports.extend(ai_txt_reports)
    json_reports.extend(ai_json_reports)

    reports = []
    for txt_file in txt_reports:
        # 提取时间戳
        timestamp = txt_file.stem.split('_')[-1]

        # 判断报告类型
        if txt_file.name.startswith("ai_tool_call_report_"):
            target_name = '_'.join(txt_file.stem.split('_')[4:-1])
            json_file = reports_dir / f"ai_tool_call_data_{target_name}_{timestamp}.json"
            report_type = "AI工具调用"
        else:
            target_name = '_'.join(txt_file.stem.split('_')[3:-1])
            json_file = reports_dir / f"file_organization_data_{target_name}_{timestamp}.json"
            report_type = "传统整理"

        reports.append({
            "timestamp": timestamp,
            "target_name": target_name,
            "txt_file": txt_file,
            "json_file": json_file if json_file.exists() else None,
            "size": txt_file.stat().st_size,
            "modified": datetime.fromtimestamp(txt_file.stat().st_mtime),
            "report_type": report_type
        })

    # 按时间排序
    reports.sort(key=lambda x: x["modified"], reverse=True)
    return reports


def show_report_list():
    """显示报告列表"""
    reports = list_reports()

    if not reports:
        print("📄 暂无报告文件")
        return

    print("📄 文件整理报告列表")
    print("=" * 60)

    for i, report in enumerate(reports, 1):
        print(f"{i:2d}. {report['target_name']} ({report['timestamp']})")
        print(f"    📅 时间: {report['modified'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"    📄 报告: {report['txt_file'].name}")
        print(f"    📊 数据: {'是' if report['json_file'] else '否'}")
        print(f"    💾 大小: {report['size']} 字节")
        print(f"    🤖 类型: {report['report_type']}")
        print()


def view_report(index: int):
    """查看指定报告"""
    reports = list_reports()

    if not reports:
        print("❌ 没有可查看的报告")
        return

    if index < 1 or index > len(reports):
        print(f"❌ 无效的报告编号，请输入 1-{len(reports)}")
        return

    report = reports[index - 1]

    print(f"📄 查看报告: {report['target_name']}")
    print("=" * 60)

    try:
        with open(report['txt_file'], 'r', encoding='utf-8') as f:
            content = f.read()
            print(content)
    except Exception as e:
        print(f"❌ 读取报告失败: {e}")


def view_json_data(index: int):
    """查看JSON数据"""
    reports = list_reports()

    if not reports:
        print("❌ 没有可查看的报告")
        return

    if index < 1 or index > len(reports):
        print(f"❌ 无效的报告编号，请输入 1-{len(reports)}")
        return

    report = reports[index - 1]

    if not report['json_file']:
        print("❌ 该报告没有对应的JSON数据文件")
        return

    print(f"📊 查看数据: {report['target_name']}")
    print("=" * 60)

    try:
        with open(report['json_file'], 'r', encoding='utf-8') as f:
            data = json.load(f)

            print(f"📅 生成时间: {data.get('timestamp', '未知')}")
            print(f"📁 目标目录: {data.get('target_path', '未知')}")
            print(f"🎯 整理策略: {data.get('strategy', '未知')}")

            analysis = data.get('analysis_result', {})
            print(f"\n📊 分析结果:")
            print(f"   文件数: {analysis.get('total_files', 0)}")
            print(f"   目录数: {analysis.get('total_directories', 0)}")
            print(f"   总大小: {analysis.get('total_size_mb', 0)} MB")

            org_result = data.get('organization_result', {})
            print(f"\n🚀 整理结果:")
            print(f"   状态: {org_result.get('status', '未知')}")

            if 'file_types' in analysis:
                print(f"\n📋 文件类型分布:")
                for file_type, count in analysis['file_types'].items():
                    print(f"   {file_type}: {count} 个")

    except Exception as e:
        print(f"❌ 读取数据失败: {e}")


def main():
    """主函数"""
    print("📄 文件整理报告查看器")
    print("=" * 40)

    while True:
        print("\n🔧 操作选项:")
        print("1. 列出所有报告")
        print("2. 查看文本报告")
        print("3. 查看JSON数据")
        print("4. 退出")

        choice = input("\n请选择操作 (1-4): ").strip()

        if choice == '1':
            show_report_list()
        elif choice == '2':
            show_report_list()
            if list_reports():
                try:
                    index = int(input("请输入报告编号: "))
                    view_report(index)
                except ValueError:
                    print("❌ 请输入有效的数字")
        elif choice == '3':
            show_report_list()
            if list_reports():
                try:
                    index = int(input("请输入报告编号: "))
                    view_json_data(index)
                except ValueError:
                    print("❌ 请输入有效的数字")
        elif choice == '4':
            print("👋 退出报告查看器")
            break
        else:
            print("❌ 无效选择，请重新输入")


if __name__ == "__main__":
    main()
