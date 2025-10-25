"""
文件整理代理 - 智能文件管理系统
"""

import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union
from datetime import datetime

from tools.file_analyzer import FileAnalyzer
from tools.file_classifier import FileClassifier
from tools.file_mover import FileMover
from tools.duplicate_detector import DuplicateDetector
from tools.file_statistics import FileStatistics
from tools.file_cleaner import FileCleaner

# 设置日志
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


class FileOrganizerAgent:
    """
    文件整理代理 - 智能文件管理系统

    提供以下核心功能：
    - 智能文件分析和分类
    - 自动目录结构创建
    - 批量文件操作
    - 重复文件检测和处理
    - 文件统计和分析
    - 智能整理建议
    """

    def __init__(self, strategy: str = "smart", target_path: Optional[str] = None,
                 backup_enabled: bool = True, dry_run: bool = False):
        """初始化文件整理代理"""
        self.strategy = strategy
        self.target_path = target_path
        self.backup_enabled = backup_enabled
        self.dry_run = dry_run

        # 初始化工具
        self.file_analyzer = FileAnalyzer()
        self.file_classifier = FileClassifier()
        self.file_mover = FileMover()
        self.duplicate_detector = DuplicateDetector()
        self.file_statistics = FileStatistics()
        self.file_cleaner = FileCleaner()

        # 整理历史记录
        self.organization_history: List[Dict] = []

    @classmethod
    async def create(
        cls,
        target_path: Optional[str] = None,
        strategy: str = "smart",
        backup_enabled: bool = True,
        dry_run: bool = False,
        **kwargs
    ) -> "FileOrganizerAgent":
        """创建文件整理代理实例"""
        instance = cls(
            target_path=target_path,
            strategy=strategy,
            backup_enabled=backup_enabled,
            dry_run=dry_run
        )
        return instance

    async def analyze_directory(self, path: str) -> Dict:
        """分析目录结构"""
        try:
            target_path = Path(path or self.target_path)
            if not target_path.exists():
                return {"error": f"目录不存在: {target_path}"}

            # 使用文件分析工具
            result = await self.file_analyzer.analyze(str(target_path), recursive=True)
            return result
        except Exception as e:
            logger.error(f"分析目录失败: {e}")
            return {"error": str(e)}

    async def create_organization_plan(self, analysis_result: Dict) -> Dict:
        """创建整理计划"""
        try:
            # 使用文件分类工具制定计划
            result = await self.file_classifier.classify_files(
                analysis_result,
                strategy=self.strategy,
                target_path=self.target_path
            )
            return result
        except Exception as e:
            logger.error(f"创建整理计划失败: {e}")
            return {"error": str(e)}

    async def execute_organization(self, plan: Dict) -> Dict:
        """执行整理操作"""
        try:
            if self.dry_run:
                logger.info("预览模式：不执行实际文件操作")
                return {"status": "preview", "plan": plan}

            # 执行文件移动操作
            result = await self.file_mover.execute_plan(
                plan=plan,
                backup=self.backup_enabled,
                target_path=self.target_path
            )

            # 记录操作历史
            self.organization_history.append({
                "timestamp": datetime.now().isoformat(),
                "plan": plan,
                "result": result
            })

            return result
        except Exception as e:
            logger.error(f"执行整理操作失败: {e}")
            return {"error": str(e)}

    async def generate_report(self, analysis_result: Dict, organization_result: Dict) -> str:
        """生成整理报告"""
        try:
            # 使用文件统计工具生成报告
            result = await self.file_statistics.generate_report(
                analysis_result=analysis_result,
                organization_result=organization_result,
                target_path=self.target_path
            )

            # 保存报告到文件
            report_file = await self._save_report_to_file(result, analysis_result, organization_result)

            return f"{result}\n\n📄 详细报告已保存到: {report_file}"
        except Exception as e:
            logger.error(f"生成报告失败: {e}")
            return f"生成报告时出错: {str(e)}"

    async def _save_report_to_file(self, report_content: str, analysis_result: Dict, organization_result: Dict) -> str:
        """保存报告到文件"""
        try:
            from datetime import datetime
            import json

            # 确定报告保存目录
            if self.target_path:
                # 保存到目标目录下的 reports 子目录
                report_dir = Path(self.target_path) / "reports"
            else:
                # 保存到当前工作目录的 reports 目录
                report_dir = Path("reports")

            report_dir.mkdir(parents=True, exist_ok=True)

            # 生成报告文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            target_name = Path(self.target_path).name if self.target_path else "unknown"
            report_file = report_dir / f"file_organization_report_{target_name}_{timestamp}.txt"

            # 生成详细报告内容
            detailed_report = self._generate_detailed_report(report_content, analysis_result, organization_result)

            # 保存报告
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(detailed_report)

            # 同时保存JSON格式的详细数据
            json_file = report_dir / f"file_organization_data_{target_name}_{timestamp}.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "timestamp": datetime.now().isoformat(),
                    "target_path": self.target_path,
                    "strategy": self.strategy,
                    "analysis_result": analysis_result,
                    "organization_result": organization_result,
                    "report_content": report_content
                }, f, ensure_ascii=False, indent=2)

            logger.info(f"报告已保存到: {report_file}")
            logger.info(f"详细数据已保存到: {json_file}")

            return str(report_file)

        except Exception as e:
            logger.error(f"保存报告失败: {e}")
            return "报告保存失败"

    def _generate_detailed_report(self, report_content: str, analysis_result: Dict, organization_result: Dict) -> str:
        """生成详细报告内容"""
        from datetime import datetime

        report = f"""
🤖 AI智能文件整理报告
{'=' * 60}
📅 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📁 目标目录: {self.target_path}
🎯 整理策略: {self.strategy}
🔧 预览模式: {'是' if self.dry_run else '否'}
💾 创建备份: {'是' if self.backup_enabled else '否'}

📊 整理前分析结果:
{'=' * 30}
📁 总文件数: {analysis_result.get('total_files', 0)}
📂 总目录数: {analysis_result.get('total_directories', 0)}
💾 总大小: {analysis_result.get('total_size_mb', 0)} MB
📅 分析时间: {analysis_result.get('analysis_time', '未知')}

📋 文件类型分布:
{self._format_file_types(analysis_result.get('file_types', {}))}

📊 整理执行结果:
{'=' * 30}
{report_content}

📈 整理效果统计:
{self._format_organization_stats(organization_result)}

💡 建议和改进:
{self._generate_suggestions(analysis_result, organization_result)}

🔍 详细文件信息:
{self._format_file_details(analysis_result.get('files', []))}

📄 报告生成完成
{'=' * 60}
        """

        return report.strip()

    def _format_file_types(self, file_types: Dict) -> str:
        """格式化文件类型统计"""
        if not file_types:
            return "   无文件类型数据"

        lines = []
        for file_type, count in sorted(file_types.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"   {file_type}: {count} 个文件")

        return "\n".join(lines) if lines else "   无文件类型数据"

    def _format_organization_stats(self, organization_result: Dict) -> str:
        """格式化整理统计"""
        if not organization_result:
            return "   无整理统计数据"

        stats = []
        if "files_moved" in organization_result:
            stats.append(f"   移动文件数: {organization_result['files_moved']}")
        if "directories_created" in organization_result:
            stats.append(f"   创建目录数: {organization_result['directories_created']}")
        if "files_renamed" in organization_result:
            stats.append(f"   重命名文件数: {organization_result['files_renamed']}")

        return "\n".join(stats) if stats else "   无整理统计数据"

    def _generate_suggestions(self, analysis_result: Dict, organization_result: Dict) -> str:
        """生成建议"""
        suggestions = []

        # 基于文件数量的建议
        total_files = analysis_result.get('total_files', 0)
        if total_files > 1000:
            suggestions.append("• 文件数量较多，建议定期整理")
        elif total_files < 10:
            suggestions.append("• 文件数量较少，当前结构良好")

        # 基于文件类型的建议
        file_types = analysis_result.get('file_types', {})
        if 'image' in file_types and file_types['image'] > 50:
            suggestions.append("• 图片文件较多，建议按日期或主题分类")
        if 'document' in file_types and file_types['document'] > 20:
            suggestions.append("• 文档文件较多，建议按项目或类型分类")

        # 基于大小的建议
        total_size = analysis_result.get('total_size_mb', 0)
        if total_size > 1000:
            suggestions.append("• 文件总大小较大，建议清理不需要的文件")

        if not suggestions:
            suggestions.append("• 文件结构良好，建议定期维护")

        return "\n".join(suggestions)

    def _format_file_details(self, files: List[Dict]) -> str:
        """格式化文件详情"""
        if not files:
            return "   无文件详情"

        # 只显示前20个文件的详情
        display_files = files[:20]
        lines = []

        for file_info in display_files:
            name = file_info.get('name', '未知')
            size = file_info.get('size', 0)
            file_type = file_info.get('type', '未知')
            created_date = file_info.get('created_date', '未知')

            size_mb = size / (1024 * 1024) if size > 0 else 0
            lines.append(f"   {name} ({file_type}, {size_mb:.2f}MB, {created_date})")

        if len(files) > 20:
            lines.append(f"   ... 还有 {len(files) - 20} 个文件")

        return "\n".join(lines) if lines else "   无文件详情"

    async def cleanup(self):
        """清理资源"""
        logger.info("清理文件整理代理资源...")
        logger.info("文件整理代理清理完成")

    async def run(self, request: Optional[str] = None) -> str:
        """运行文件整理代理"""
        try:
            logger.info(f"开始文件整理任务: {request}")

            # 如果请求包含路径信息，提取目标路径
            if request and ("整理" in request or "处理" in request or "分析" in request):
                # 改进的路径提取逻辑
                import re

                # 尝试多种路径匹配模式
                patterns = [
                    r'(?:整理|处理|分析)\s+([^\s]+)',  # 原有模式
                    r'([A-Za-z]:[^\s]*)',  # Windows绝对路径
                    r'([A-Za-z]:[^\s]*)',  # Windows绝对路径（重复，确保匹配）
                    r'([/][^\s]*)',  # Unix绝对路径
                    r'([A-Za-z]:[^\\s]*)',  # Windows路径（转义）
                ]

                for pattern in patterns:
                    path_match = re.search(pattern, request)
                    if path_match:
                        extracted_path = path_match.group(1)
                        # 验证路径是否有效
                        if Path(extracted_path).exists():
                            self.target_path = extracted_path
                            logger.info(f"从用户输入中提取到目标路径: {self.target_path}")
                            break

            # 执行文件整理流程
            if not self.target_path:
                return "错误：未指定目标目录"

            # 1. 分析目录
            logger.info("正在分析目录...")
            analysis_result = await self.analyze_directory(self.target_path)
            if "error" in analysis_result:
                return f"分析失败: {analysis_result['error']}"

            # 2. 创建整理计划
            logger.info("正在创建整理计划...")
            plan = await self.create_organization_plan(analysis_result)
            if "error" in plan:
                return f"创建计划失败: {plan['error']}"

            # 3. 执行整理
            logger.info("正在执行整理...")
            result = await self.execute_organization(plan)
            if "error" in result:
                return f"执行整理失败: {result['error']}"

            # 4. 生成报告
            logger.info("正在生成报告...")
            report = await self.generate_report(analysis_result, result)

            return f"文件整理完成！\n\n{report}"

        except Exception as e:
            logger.error(f"文件整理代理运行失败: {e}")
            return f"文件整理失败: {str(e)}"
        finally:
            await self.cleanup()
