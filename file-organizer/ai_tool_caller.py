"""
AI工具调用系统
让AI能够直接调用文件整理工具，实现真正的智能文件整理
"""

import json
import asyncio
import logging
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from llm_client import MoonshotLLMClient, load_llm_config
from tools.file_analyzer import FileAnalyzer
from tools.file_classifier import FileClassifier
from tools.file_mover import FileMover
from tools.file_statistics import FileStatistics
from tools.duplicate_detector import DuplicateDetector
from tools.file_cleaner import FileCleaner

logger = logging.getLogger(__name__)


class ToolType(Enum):
    """工具类型"""
    ANALYZE = "analyze"
    CLASSIFY = "classify"
    MOVE = "move"
    STATISTICS = "statistics"
    DETECT_DUPLICATES = "detect_duplicates"
    CLEAN = "clean"


@dataclass
class ToolDefinition:
    """工具定义"""
    name: str
    description: str
    parameters: Dict[str, Any]
    example_usage: str
    tool_type: ToolType


class AIToolCaller:
    """AI工具调用器"""

    def __init__(self, config_path: str = "config.toml"):
        """初始化AI工具调用器"""
        self.config_path = config_path
        self.llm_client: Optional[MoonshotLLMClient] = None

        # 初始化工具
        self.tools = {
            "file_analyzer": FileAnalyzer(),
            "file_classifier": FileClassifier(),
            "file_mover": FileMover(),
            "file_statistics": FileStatistics(),
            "duplicate_detector": DuplicateDetector(),
            "file_cleaner": FileCleaner()
        }

        # 工具定义
        self.tool_definitions = self._initialize_tool_definitions()

        # 工具调用映射
        self.tool_call_mapping = {
            "analyze_directory": self._call_analyze_directory,
            "classify_files": self._call_classify_files,
            "move_files": self._call_move_files,
            "generate_statistics": self._call_generate_statistics,
            "detect_duplicates": self._call_detect_duplicates,
            "clean_files": self._call_clean_files
        }

    def _initialize_tool_definitions(self) -> List[ToolDefinition]:
        """初始化工具定义"""
        return [
            ToolDefinition(
                name="analyze_directory",
                description="分析目录结构和文件信息",
                parameters={
                    "path": {"type": "string", "description": "要分析的目录路径", "required": True},
                    "recursive": {"type": "boolean", "description": "是否递归分析子目录", "required": False, "default": True}
                },
                example_usage="analyze_directory(path='/path/to/directory', recursive=True)",
                tool_type=ToolType.ANALYZE
            ),
            ToolDefinition(
                name="classify_files",
                description="根据策略对文件进行分类",
                parameters={
                    "analysis_result": {"type": "object", "description": "文件分析结果", "required": True},
                    "strategy": {"type": "string", "description": "分类策略", "required": True},
                    "target_path": {"type": "string", "description": "目标路径", "required": False}
                },
                example_usage="classify_files(analysis_result=analysis_data, strategy='smart')",
                tool_type=ToolType.CLASSIFY
            ),
            ToolDefinition(
                name="move_files",
                description="执行文件移动和重命名操作",
                parameters={
                    "plan": {"type": "object", "description": "移动计划", "required": True},
                    "backup": {"type": "boolean", "description": "是否创建备份", "required": False, "default": True},
                    "target_path": {"type": "string", "description": "目标路径", "required": False}
                },
                example_usage="move_files(plan=move_plan, backup=True)",
                tool_type=ToolType.MOVE
            ),
            ToolDefinition(
                name="generate_statistics",
                description="生成文件统计报告",
                parameters={
                    "analysis_result": {"type": "object", "description": "分析结果", "required": True},
                    "organization_result": {"type": "object", "description": "整理结果", "required": False},
                    "target_path": {"type": "string", "description": "目标路径", "required": False}
                },
                example_usage="generate_statistics(analysis_result=analysis_data)",
                tool_type=ToolType.STATISTICS
            ),
            ToolDefinition(
                name="detect_duplicates",
                description="检测重复文件",
                parameters={
                    "path": {"type": "string", "description": "检测路径", "required": True},
                    "recursive": {"type": "boolean", "description": "是否递归检测", "required": False, "default": True}
                },
                example_usage="detect_duplicates(path='/path/to/directory')",
                tool_type=ToolType.DETECT_DUPLICATES
            ),
            ToolDefinition(
                name="clean_files",
                description="清理不必要的文件",
                parameters={
                    "path": {"type": "string", "description": "清理路径", "required": True},
                    "file_types": {"type": "array", "description": "要清理的文件类型", "required": False},
                    "dry_run": {"type": "boolean", "description": "是否预览模式", "required": False, "default": False}
                },
                example_usage="clean_files(path='/path/to/directory', file_types=['.tmp', '.log'])",
                tool_type=ToolType.CLEAN
            )
        ]

    async def __aenter__(self):
        """异步上下文管理器入口"""
        config = load_llm_config(self.config_path)
        self.llm_client = MoonshotLLMClient(config)
        await self.llm_client.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.llm_client:
            await self.llm_client.__aexit__(exc_type, exc_val, exc_tb)

    def get_tools_description(self) -> str:
        """获取工具描述，用于AI理解可用工具"""
        tools_desc = []
        for tool_def in self.tool_definitions:
            tools_desc.append(f"""
工具名称: {tool_def.name}
描述: {tool_def.description}
参数: {json.dumps(tool_def.parameters, ensure_ascii=False, indent=2)}
示例: {tool_def.example_usage}
            """.strip())

        return "\n\n".join(tools_desc)

    async def process_user_request(self, user_input: str, target_path: Optional[str] = None) -> Dict[str, Any]:
        """处理用户请求，让AI决定调用哪些工具"""
        if not self.llm_client:
            raise RuntimeError("LLM客户端未初始化")

        # 构建系统提示，包含工具描述
        system_prompt = f"""你是一个专业的文件整理AI助手。你可以调用以下工具来完成文件整理任务：

{self.get_tools_description()}

请根据用户的需求，决定需要调用哪些工具，以及调用的顺序。你可以：
1. 分析目录结构
2. 检测重复文件
3. 清理不必要文件
4. 对文件进行分类
5. 移动和重命名文件
6. 生成统计报告

请以JSON格式返回你的工具调用计划：
{{
    "reasoning": "分析用户需求和制定计划的原因",
    "tool_calls": [
        {{
            "tool_name": "工具名称",
            "parameters": {{"参数名": "参数值"}},
            "reason": "调用此工具的原因"
        }}
    ],
    "expected_outcome": "预期结果"
}}"""

        user_prompt = f"""用户需求: {user_input}
目标路径: {target_path or "未指定"}

请分析这个需求，制定工具调用计划。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        # 调用LLM获取工具调用计划
        result = await self.llm_client.chat_completion(messages)

        if not result["success"]:
            return {
                "success": False,
                "error": f"LLM调用失败: {result.get('error', '未知错误')}"
            }

        try:
            # 解析AI返回的工具调用计划
            content = result["content"]
            if "```json" in content:
                json_start = content.find("```json") + 7
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            elif "{" in content and "}" in content:
                json_start = content.find("{")
                json_end = content.rfind("}") + 1
                content = content[json_start:json_end]

            plan = json.loads(content)
            return {
                "success": True,
                "plan": plan,
                "raw_response": result["content"]
            }
        except json.JSONDecodeError as e:
            logger.error(f"解析AI响应失败: {e}")
            return {
                "success": False,
                "error": f"解析AI响应失败: {str(e)}",
                "raw_response": result["content"]
            }

    async def execute_tool_calls(self, plan: Dict[str, Any], target_path: Optional[str] = None) -> Dict[str, Any]:
        """执行AI制定的工具调用计划"""
        if not plan.get("tool_calls"):
            return {
                "success": False,
                "error": "没有工具调用计划"
            }

        results = []
        context = {"target_path": target_path}

        for i, tool_call in enumerate(plan["tool_calls"]):
            tool_name = tool_call.get("tool_name")
            parameters = tool_call.get("parameters", {})
            reason = tool_call.get("reason", "")

            logger.info(f"执行工具调用 {i+1}/{len(plan['tool_calls'])}: {tool_name}")
            logger.info(f"参数: {parameters}")
            logger.info(f"原因: {reason}")

            try:
                # 执行工具调用
                if tool_name in self.tool_call_mapping:
                    result = await self.tool_call_mapping[tool_name](parameters, context)
                    results.append({
                        "tool_name": tool_name,
                        "success": True,
                        "result": result,
                        "reason": reason
                    })
                else:
                    results.append({
                        "tool_name": tool_name,
                        "success": False,
                        "error": f"未知工具: {tool_name}",
                        "reason": reason
                    })
            except Exception as e:
                logger.error(f"工具调用失败 {tool_name}: {e}")
                results.append({
                    "tool_name": tool_name,
                    "success": False,
                    "error": str(e),
                    "reason": reason
                })

        # 统计执行结果
        successful_calls = [r for r in results if r["success"]]
        failed_calls = [r for r in results if not r["success"]]

        return {
            "success": len(failed_calls) == 0,
            "total_calls": len(results),
            "successful_calls": len(successful_calls),
            "failed_calls": len(failed_calls),
            "results": results,
            "context": context
        }

    # 工具调用实现
    async def _call_analyze_directory(self, parameters: Dict, context: Dict) -> Dict[str, Any]:
        """调用目录分析工具"""
        path = parameters.get("path") or context.get("target_path")
        if not path:
            return {"error": "缺少路径参数"}

        recursive = parameters.get("recursive", True)
        result = await self.tools["file_analyzer"].analyze(path, recursive)

        # 保存分析结果到上下文
        context["analysis_result"] = result
        return result

    async def _call_classify_files(self, parameters: Dict, context: Dict) -> Dict[str, Any]:
        """调用文件分类工具"""
        analysis_result = parameters.get("analysis_result") or context.get("analysis_result")
        if not analysis_result:
            return {"error": "缺少分析结果"}

        strategy = parameters.get("strategy", "smart")
        target_path = parameters.get("target_path") or context.get("target_path")

        result = await self.tools["file_classifier"].classify_files(
            analysis_result, strategy, target_path
        )

        # 保存分类结果到上下文
        context["classification_result"] = result
        return result

    async def _call_move_files(self, parameters: Dict, context: Dict) -> Dict[str, Any]:
        """调用文件移动工具"""
        plan = parameters.get("plan") or context.get("classification_result")
        if not plan:
            return {"error": "缺少移动计划"}

        backup = parameters.get("backup", True)
        target_path = parameters.get("target_path") or context.get("target_path")

        # 确保plan是字典类型
        if isinstance(plan, str):
            try:
                import json
                plan = json.loads(plan)
            except:
                return {"error": "移动计划格式错误"}

        result = await self.tools["file_mover"].execute_plan(plan, backup, target_path)

        # 保存移动结果到上下文
        context["move_result"] = result
        return result

    async def _call_generate_statistics(self, parameters: Dict, context: Dict) -> Dict[str, Any]:
        """调用统计工具"""
        analysis_result = parameters.get("analysis_result") or context.get("analysis_result")
        if not analysis_result:
            return {"error": "缺少分析结果"}

        organization_result = parameters.get("organization_result") or context.get("move_result")
        target_path = parameters.get("target_path") or context.get("target_path")

        # 确保analysis_result是字典类型
        if isinstance(analysis_result, str):
            try:
                import json
                analysis_result = json.loads(analysis_result)
            except:
                return {"error": "分析结果格式错误"}

        result = await self.tools["file_statistics"].generate_report(
            analysis_result, organization_result, target_path
        )

        # 保存报告到文件
        if isinstance(result, str):
            report_file = await self._save_report_to_file(result, analysis_result, organization_result, target_path)
            return {
                "success": True,
                "report_content": result,
                "report_file": report_file,
                "message": f"报告已保存到: {report_file}"
            }

        return result

    async def _call_detect_duplicates(self, parameters: Dict, context: Dict) -> Dict[str, Any]:
        """调用重复文件检测工具"""
        path = parameters.get("path") or context.get("target_path")
        if not path:
            return {"error": "缺少路径参数"}

        recursive = parameters.get("recursive", True)
        result = await self.tools["duplicate_detector"].execute(path=path, recursive=recursive)

        return result

    async def _call_clean_files(self, parameters: Dict, context: Dict) -> Dict[str, Any]:
        """调用文件清理工具"""
        path = parameters.get("path") or context.get("target_path")
        if not path:
            return {"error": "缺少路径参数"}

        file_types = parameters.get("file_types", [])
        dry_run = parameters.get("dry_run", False)

        result = await self.tools["file_cleaner"].execute(
            path=path, file_types=file_types, dry_run=dry_run
        )

        return result

    async def _save_report_to_file(self, report_content: str, analysis_result: Dict,
                                  organization_result: Optional[Dict], target_path: Optional[str]) -> str:
        """保存报告到文件"""
        try:
            from datetime import datetime
            import json

            # 确定报告保存目录
            if target_path:
                # 保存到目标目录下的 reports 子目录
                report_dir = Path(target_path) / "reports"
            else:
                # 保存到当前工作目录的 reports 目录
                report_dir = Path("reports")

            report_dir.mkdir(parents=True, exist_ok=True)

            # 生成报告文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            target_name = Path(target_path).name if target_path else "unknown"
            report_file = report_dir / f"ai_tool_call_report_{target_name}_{timestamp}.txt"

            # 生成详细报告内容
            detailed_report = self._generate_ai_report(report_content, analysis_result, organization_result, target_path)

            # 保存报告
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(detailed_report)

            # 同时保存JSON格式的详细数据
            json_file = report_dir / f"ai_tool_call_data_{target_name}_{timestamp}.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "timestamp": datetime.now().isoformat(),
                    "target_path": target_path,
                    "analysis_result": analysis_result,
                    "organization_result": organization_result,
                    "report_content": report_content
                }, f, ensure_ascii=False, indent=2)

            logger.info(f"AI工具调用报告已保存到: {report_file}")
            logger.info(f"AI工具调用数据已保存到: {json_file}")

            return str(report_file)

        except Exception as e:
            logger.error(f"保存AI工具调用报告失败: {e}")
            return "报告保存失败"

    def _generate_ai_report(self, report_content: str, analysis_result: Dict,
                           organization_result: Optional[Dict], target_path: Optional[str]) -> str:
        """生成AI工具调用报告内容"""
        from datetime import datetime

        report = f"""
🤖 AI工具调用文件整理报告
{'=' * 60}
📅 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📁 目标目录: {target_path or '未指定'}
🎯 整理模式: AI工具调用

📊 文件分析结果:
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

💡 AI工具调用总结:
{self._generate_ai_summary(analysis_result, organization_result)}

🔍 详细文件信息:
{self._format_file_details(analysis_result.get('files', []))}

📄 AI工具调用报告生成完成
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

    def _format_organization_stats(self, organization_result: Optional[Dict]) -> str:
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

    def _generate_ai_summary(self, analysis_result: Dict, organization_result: Optional[Dict]) -> str:
        """生成AI工具调用总结"""
        summary = []

        # 基于文件数量的总结
        total_files = analysis_result.get('total_files', 0)
        if total_files > 0:
            summary.append(f"• 成功分析了 {total_files} 个文件")

        # 基于整理结果的总结
        if organization_result:
            if "files_moved" in organization_result:
                summary.append(f"• 移动了 {organization_result['files_moved']} 个文件")
            if "directories_created" in organization_result:
                summary.append(f"• 创建了 {organization_result['directories_created']} 个目录")

        if not summary:
            summary.append("• AI工具调用完成，文件整理成功")

        return "\n".join(summary)

    def _format_file_details(self, files: list) -> str:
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

    async def run_ai_workflow(self, user_input: str, target_path: Optional[str] = None) -> Dict[str, Any]:
        """运行完整的AI工作流 - 按照理想的执行流程"""
        try:
            print("🤖 开始AI智能文件整理工作流")
            print("=" * 50)

            # 1. 分析目录 (对应 test_execution.py 中的 analyze_directory)
            print("📁 步骤1: AI分析目录结构...")
            analysis_result = await self._ai_analyze_directory(target_path)
            if not analysis_result.get("success", False):
                return {
                    "success": False,
                    "error": f"目录分析失败: {analysis_result.get('error', '未知错误')}"
                }

            print("✅ 目录分析成功")
            print(f"   文件数量: {analysis_result.get('data', {}).get('total_files', 0)}")
            print(f"   目录数量: {analysis_result.get('data', {}).get('total_directories', 0)}")
            print(f"   总大小: {analysis_result.get('data', {}).get('total_size_mb', 0)} MB")

            # 2. 创建整理计划 (对应 test_execution.py 中的 create_organization_plan)
            print("\n📋 步骤2: AI创建整理计划...")
            plan_result = await self._ai_create_organization_plan(analysis_result["data"], user_input)
            if not plan_result.get("success", False):
                return {
                    "success": False,
                    "error": f"创建计划失败: {plan_result.get('error', '未知错误')}"
                }

            print("✅ 整理计划创建成功")
            print(f"   策略: {plan_result.get('data', {}).get('strategy', 'unknown')}")
            print(f"   目录数量: {len(plan_result.get('data', {}).get('directories', {}))}")
            print(f"   文件移动数量: {len(plan_result.get('data', {}).get('file_moves', []))}")

            # 3. 执行整理 (对应 test_execution.py 中的 execute_organization)
            print("\n🚀 步骤3: AI执行整理操作...")
            execution_result = await self._ai_execute_organization(plan_result["data"], target_path)
            if not execution_result.get("success", False):
                return {
                    "success": False,
                    "error": f"执行失败: {execution_result.get('error', '未知错误')}"
                }

            print("✅ 整理执行成功")
            print(f"   状态: {execution_result.get('data', {}).get('status', 'unknown')}")

            # 4. 生成报告 (对应 test_execution.py 中的 generate_report)
            print("\n📊 步骤4: AI生成整理报告...")
            report_result = await self._ai_generate_report(
                analysis_result["data"],
                execution_result["data"],
                target_path
            )

            print("✅ 报告生成成功")
            print(f"   报告长度: {len(report_result.get('data', ''))} 字符")

            # 5. 清理资源
            print("\n🧹 步骤5: 清理资源...")
            await self._cleanup_resources()
            print("✅ 资源清理完成")

            print("\n🎉 AI智能文件整理工作流完成!")
            print("=" * 50)

            return {
                "success": True,
                "user_input": user_input,
                "target_path": target_path,
                "analysis_result": analysis_result["data"],
                "plan_result": plan_result["data"],
                "execution_result": execution_result["data"],
                "final_report": report_result.get("data", ""),
                "workflow_summary": {
                    "files_analyzed": analysis_result["data"].get("total_files", 0),
                    "directories_created": plan_result["data"].get("directories", {}),
                    "files_moved": execution_result["data"].get("files_moved", 0),
                    "status": execution_result["data"].get("status", "unknown")
                }
            }

        except Exception as e:
            logger.error(f"AI工作流执行失败: {e}")
            return {
                "success": False,
                "error": f"AI工作流执行失败: {str(e)}"
            }

    async def _ai_analyze_directory(self, target_path: Optional[str]) -> Dict[str, Any]:
        """AI分析目录结构"""
        try:
            if not target_path:
                return {"success": False, "error": "缺少目标路径"}

            result = await self.tools["file_analyzer"].analyze(target_path, recursive=True)

            if "error" in result:
                return {"success": False, "error": result["error"]}

            return {"success": True, "data": result}
        except Exception as e:
            return {"success": False, "error": f"分析目录失败: {str(e)}"}

    async def _ai_create_organization_plan(self, analysis_result: Dict, user_input: str) -> Dict[str, Any]:
        """AI创建整理计划"""
        try:
            # 使用AI分析用户需求，选择最佳策略
            if self.llm_client:
                strategy_result = await self._ai_select_strategy(user_input, analysis_result)
                strategy = strategy_result.get("strategy", "smart")
            else:
                strategy = "smart"

            result = await self.tools["file_classifier"].classify_files(
                analysis_result, strategy, None
            )

            if "error" in result:
                return {"success": False, "error": result["error"]}

            return {"success": True, "data": result}
        except Exception as e:
            return {"success": False, "error": f"创建计划失败: {str(e)}"}

    async def _ai_execute_organization(self, plan: Dict, target_path: Optional[str] = None) -> Dict[str, Any]:
        """AI执行整理操作"""
        try:
            result = await self.tools["file_mover"].execute_plan(plan, backup=True, target_path=target_path)

            if "error" in result:
                return {"success": False, "error": result["error"]}

            return {"success": True, "data": result}
        except Exception as e:
            return {"success": False, "error": f"执行整理失败: {str(e)}"}

    async def _ai_generate_report(self, analysis_result: Dict, execution_result: Dict, target_path: Optional[str]) -> Dict[str, Any]:
        """AI生成整理报告"""
        try:
            result = await self.tools["file_statistics"].generate_report(
                analysis_result, execution_result, target_path
            )

            # 保存报告到文件
            if isinstance(result, str):
                report_file = await self._save_report_to_file(result, analysis_result, execution_result, target_path)
                return {
                    "success": True,
                    "data": result,
                    "report_file": report_file
                }

            return {"success": True, "data": result}
        except Exception as e:
            return {"success": False, "error": f"生成报告失败: {str(e)}"}

    async def _ai_select_strategy(self, user_input: str, analysis_result: Dict) -> Dict[str, Any]:
        """AI选择最佳策略"""
        try:
            if not self.llm_client:
                return {"strategy": "smart"}

            # 构建策略选择提示
            system_prompt = """你是一个专业的文件整理策略选择器。请根据用户需求和文件分析结果，选择最适合的整理策略。

可用策略：
1. smart - 智能分类（推荐）
2. by_type - 按文件类型分类
3. by_date - 按创建日期分类
4. by_size - 按文件大小分类
5. by_usage - 按文件用途分类

请分析用户需求，推荐最佳策略。"""

            user_prompt = f"""用户需求: {user_input}

文件分析结果:
- 总文件数: {analysis_result.get('total_files', 0)}
- 文件类型: {list(analysis_result.get('file_types', {}).keys())}
- 总大小: {analysis_result.get('total_size_mb', 0)} MB

请推荐最适合的整理策略。"""

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]

            result = await self.llm_client.chat_completion(messages)

            if result["success"]:
                content = result["content"].lower()
                if "by_type" in content or "按类型" in content:
                    return {"strategy": "by_type"}
                elif "by_date" in content or "按日期" in content:
                    return {"strategy": "by_date"}
                elif "by_size" in content or "按大小" in content:
                    return {"strategy": "by_size"}
                elif "by_usage" in content or "按用途" in content:
                    return {"strategy": "by_usage"}
                else:
                    return {"strategy": "smart"}
            else:
                return {"strategy": "smart"}

        except Exception as e:
            logger.error(f"AI策略选择失败: {e}")
            return {"strategy": "smart"}

    async def _cleanup_resources(self):
        """清理资源"""
        try:
            # 清理工具资源
            for tool in self.tools.values():
                if hasattr(tool, 'cleanup'):
                    await tool.cleanup()

            logger.info("AI工具调用资源清理完成")
        except Exception as e:
            logger.error(f"资源清理失败: {e}")

    async def _generate_final_report(self, user_input: str, plan_result: Dict,
                                  execution_result: Dict, target_path: Optional[str]) -> str:
        """生成最终报告"""
        if not self.llm_client:
            return "无法生成报告：LLM客户端未初始化"

        system_prompt = """你是一个专业的文件整理报告生成器。请根据AI工具调用的执行结果，生成详细的整理报告。

报告应包括：
1. 用户需求分析
2. 执行的工具调用
3. 每个工具的执行结果
4. 整体效果评估
5. 改进建议"""

        user_prompt = f"""请生成文件整理报告：

用户需求: {user_input}
目标路径: {target_path or "未指定"}

AI制定的计划:
{json.dumps(plan_result.get("plan", {}), ensure_ascii=False, indent=2)}

工具执行结果:
{json.dumps(execution_result, ensure_ascii=False, indent=2)}

请生成详细的整理报告。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = await self.llm_client.chat_completion(messages)

        if result["success"]:
            return result["content"]
        else:
            return f"报告生成失败: {result.get('error', '未知错误')}"


# 便捷函数
async def run_ai_file_organization(user_input: str, target_path: Optional[str] = None,
                                 config_path: str = "config.toml") -> Dict[str, Any]:
    """运行AI文件整理（便捷函数）"""
    async with AIToolCaller(config_path) as caller:
        return await caller.run_ai_workflow(user_input, target_path)
