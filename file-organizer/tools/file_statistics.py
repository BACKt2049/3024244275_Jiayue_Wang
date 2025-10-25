"""
文件统计工具 - 生成文件统计报告
"""

from pathlib import Path
from typing import Dict, List, Optional, Any, ClassVar
from datetime import datetime
from collections import defaultdict

from .base_tool import BaseTool


class FileStatistics(BaseTool):
    """文件统计工具 - 生成文件统计报告"""

    name: str = "file_statistics"
    description: str = """文件统计工具，提供以下统计信息：
    - 文件数量和大小统计
    - 文件类型分布
    - 日期分布统计
    - 目录结构分析
    - 整理前后对比"""

    parameters: dict = {
        "type": "object",
        "properties": {
            "analysis_result": {
                "type": "object",
                "description": "文件分析结果"
            },
            "organization_result": {
                "type": "object",
                "description": "整理操作结果"
            },
            "target_path": {
                "type": "string",
                "description": "目标目录路径"
            },
            "format": {
                "type": "string",
                "description": "报告格式: text, json, html",
                "default": "text"
            }
        },
        "required": ["analysis_result"]
    }

    async def execute(
        self,
        analysis_result: Dict[str, Any],
        organization_result: Optional[Dict[str, Any]] = None,
        target_path: Optional[str] = None,
        format: str = "text",
        **kwargs
    ) -> Dict[str, Any]:
        """生成文件统计报告"""
        try:
            if format == "json":
                report = await self._generate_json_report(analysis_result, organization_result)
            elif format == "html":
                report = await self._generate_html_report(analysis_result, organization_result)
            else:
                report = await self._generate_text_report(analysis_result, organization_result)

            return self.success_response(report)

        except Exception as e:
            return self.fail_response(f"生成统计报告失败: {str(e)}")

    async def _generate_text_report(
        self,
        analysis_result: Dict[str, Any],
        organization_result: Optional[Dict[str, Any]] = None
    ) -> str:
        """生成文本格式报告"""
        report_lines = []
        report_lines.append("=" * 60)
        report_lines.append("文件整理统计报告")
        report_lines.append("=" * 60)
        report_lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")

        # 基本统计信息
        report_lines.append("📊 基本统计信息")
        report_lines.append("-" * 30)
        report_lines.append(f"总文件数: {analysis_result.get('total_files', 0)}")
        report_lines.append(f"总目录数: {analysis_result.get('total_directories', 0)}")
        report_lines.append(f"总大小: {analysis_result.get('total_size_mb', 0):.2f} MB")
        report_lines.append("")

        # 文件类型分布
        file_types = analysis_result.get('file_types', {})
        if file_types:
            report_lines.append("📁 文件类型分布")
            report_lines.append("-" * 30)
            for file_type, count in sorted(file_types.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / analysis_result.get('total_files', 1)) * 100
                report_lines.append(f"{file_type}: {count} 个 ({percentage:.1f}%)")
            report_lines.append("")

        # 日期分布
        date_distribution = analysis_result.get('date_distribution', {})
        if date_distribution:
            report_lines.append("📅 创建日期分布")
            report_lines.append("-" * 30)
            for date, count in sorted(date_distribution.items(), reverse=True)[:10]:
                report_lines.append(f"{date}: {count} 个文件")
            report_lines.append("")

        # 大文件统计
        large_files = await self._get_large_files(analysis_result)
        if large_files:
            report_lines.append("📦 大文件列表 (前10个)")
            report_lines.append("-" * 30)
            for file_info in large_files[:10]:
                size_mb = file_info['size'] / (1024 * 1024)
                report_lines.append(f"{file_info['name']}: {size_mb:.2f} MB")
            report_lines.append("")

        # 整理操作结果
        if organization_result:
            report_lines.append("🔄 整理操作结果")
            report_lines.append("-" * 30)
            summary = organization_result.get('summary', {})
            report_lines.append(f"成功移动: {summary.get('successful', 0)} 个文件")
            report_lines.append(f"失败操作: {summary.get('failed', 0)} 个文件")
            report_lines.append(f"创建目录: {summary.get('directories_created', 0)} 个")
            report_lines.append("")

        # 建议
        suggestions = await self._generate_suggestions(analysis_result)
        if suggestions:
            report_lines.append("💡 整理建议")
            report_lines.append("-" * 30)
            for suggestion in suggestions:
                report_lines.append(f"• {suggestion}")
            report_lines.append("")

        report_lines.append("=" * 60)

        return "\n".join(report_lines)

    async def _generate_json_report(
        self,
        analysis_result: Dict[str, Any],
        organization_result: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """生成JSON格式报告"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "basic_stats": {
                "total_files": analysis_result.get('total_files', 0),
                "total_directories": analysis_result.get('total_directories', 0),
                "total_size_bytes": analysis_result.get('total_size', 0),
                "total_size_mb": analysis_result.get('total_size_mb', 0)
            },
            "file_type_distribution": analysis_result.get('file_types', {}),
            "date_distribution": analysis_result.get('date_distribution', {}),
            "large_files": await self._get_large_files(analysis_result),
            "suggestions": await self._generate_suggestions(analysis_result)
        }

        if organization_result:
            report["organization_results"] = {
                "successful_operations": organization_result.get('summary', {}).get('successful', 0),
                "failed_operations": organization_result.get('summary', {}).get('failed', 0),
                "directories_created": organization_result.get('summary', {}).get('directories_created', 0)
            }

        return report

    async def _generate_html_report(
        self,
        analysis_result: Dict[str, Any],
        organization_result: Optional[Dict[str, Any]] = None
    ) -> str:
        """生成HTML格式报告"""
        html_lines = []
        html_lines.append("<!DOCTYPE html>")
        html_lines.append("<html><head>")
        html_lines.append("<title>文件整理统计报告</title>")
        html_lines.append("<style>")
        html_lines.append("body { font-family: Arial, sans-serif; margin: 20px; }")
        html_lines.append("h1, h2 { color: #333; }")
        html_lines.append("table { border-collapse: collapse; width: 100%; }")
        html_lines.append("th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }")
        html_lines.append("th { background-color: #f2f2f2; }")
        html_lines.append("</style>")
        html_lines.append("</head><body>")

        html_lines.append("<h1>文件整理统计报告</h1>")
        html_lines.append(f"<p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>")

        # 基本统计
        html_lines.append("<h2>基本统计信息</h2>")
        html_lines.append("<table>")
        html_lines.append(f"<tr><td>总文件数</td><td>{analysis_result.get('total_files', 0)}</td></tr>")
        html_lines.append(f"<tr><td>总目录数</td><td>{analysis_result.get('total_directories', 0)}</td></tr>")
        html_lines.append(f"<tr><td>总大小</td><td>{analysis_result.get('total_size_mb', 0):.2f} MB</td></tr>")
        html_lines.append("</table>")

        # 文件类型分布
        file_types = analysis_result.get('file_types', {})
        if file_types:
            html_lines.append("<h2>文件类型分布</h2>")
            html_lines.append("<table>")
            html_lines.append("<tr><th>文件类型</th><th>数量</th><th>百分比</th></tr>")
            for file_type, count in sorted(file_types.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / analysis_result.get('total_files', 1)) * 100
                html_lines.append(f"<tr><td>{file_type}</td><td>{count}</td><td>{percentage:.1f}%</td></tr>")
            html_lines.append("</table>")

        # 整理操作结果
        if organization_result:
            html_lines.append("<h2>整理操作结果</h2>")
            summary = organization_result.get('summary', {})
            html_lines.append("<table>")
            html_lines.append(f"<tr><td>成功移动</td><td>{summary.get('successful', 0)} 个文件</td></tr>")
            html_lines.append(f"<tr><td>失败操作</td><td>{summary.get('failed', 0)} 个文件</td></tr>")
            html_lines.append(f"<tr><td>创建目录</td><td>{summary.get('directories_created', 0)} 个</td></tr>")
            html_lines.append("</table>")

        html_lines.append("</body></html>")

        return "\n".join(html_lines)

    async def _get_large_files(self, analysis_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """获取大文件列表"""
        files = analysis_result.get('files', [])
        # 按大小排序，返回前20个大文件
        large_files = sorted(files, key=lambda x: x.get('size', 0), reverse=True)
        return large_files[:20]

    async def _generate_suggestions(self, analysis_result: Dict[str, Any]) -> List[str]:
        """生成整理建议"""
        suggestions = []

        # 基于文件类型分布的建议
        file_types = analysis_result.get('file_types', {})
        total_files = analysis_result.get('total_files', 0)

        if file_types.get('image', 0) > total_files * 0.3:
            suggestions.append("图片文件较多，建议创建专门的图片目录")

        if file_types.get('document', 0) > total_files * 0.2:
            suggestions.append("文档文件较多，建议按类型或日期分类")

        if file_types.get('video', 0) > 10:
            suggestions.append("视频文件较多，建议按日期或主题分类")

        # 基于文件大小的建议
        total_size_mb = analysis_result.get('total_size_mb', 0)
        if total_size_mb > 1000:
            suggestions.append("文件总大小超过1GB，建议定期清理不需要的文件")

        # 基于日期的建议
        date_distribution = analysis_result.get('date_distribution', {})
        if len(date_distribution) > 30:
            suggestions.append("文件创建时间跨度较大，建议按年份分类")

        # 通用建议
        if total_files > 100:
            suggestions.append("文件数量较多，建议使用智能分类策略")

        if not suggestions:
            suggestions.append("文件结构良好，建议定期维护")

        return suggestions
    
    async def generate_report(self, analysis_result: Dict, organization_result: Optional[Dict] = None, target_path: Optional[str] = None) -> str:
        """简化的生成报告方法"""
        try:
            result = await self.execute(
                analysis_result=analysis_result,
                organization_result=organization_result,
                target_path=target_path
            )
            if result.get("success"):
                return result.get("data", "报告生成失败")
            else:
                return result.get("message", "报告生成失败")
        except Exception as e:
            return f"生成报告失败: {str(e)}"
