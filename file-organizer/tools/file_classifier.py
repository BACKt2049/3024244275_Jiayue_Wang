"""
文件分类工具 - 智能文件分类和整理策略
"""

from typing import Dict, List, Optional, Any, ClassVar
from pathlib import Path
from datetime import datetime

from .base_tool import BaseTool


class FileClassifier(BaseTool):
    """文件分类工具 - 智能文件分类和整理策略"""

    name: str = "file_classifier"
    description: str = """智能文件分类工具，支持多种分类策略：
    - 按文件类型分类
    - 按日期分类
    - 按大小分类
    - 按用途分类
    - 智能混合分类"""

    parameters: dict = {
        "type": "object",
        "properties": {
            "analysis_result": {
                "type": "object",
                "description": "文件分析结果"
            },
            "strategy": {
                "type": "string",
                "description": "分类策略: smart, by_type, by_date, by_size, by_usage",
                "default": "smart"
            },
            "target_path": {
                "type": "string",
                "description": "目标整理目录"
            },
            "custom_rules": {
                "type": "object",
                "description": "自定义分类规则"
            }
        },
        "required": ["analysis_result"]
    }

    # 文件类型映射
    FILE_TYPE_MAPPING: ClassVar[Dict[str, List[str]]] = {
        "image": ["jpg", "jpeg", "png", "gif", "bmp", "svg", "webp", "tiff", "ico"],
        "video": ["mp4", "avi", "mkv", "mov", "wmv", "flv", "webm", "m4v"],
        "audio": ["mp3", "wav", "flac", "aac", "ogg", "wma", "m4a"],
        "document": ["pdf", "doc", "docx", "txt", "rtf", "odt", "pages"],
        "spreadsheet": ["xls", "xlsx", "csv", "ods", "numbers"],
        "presentation": ["ppt", "pptx", "odp", "key"],
        "archive": ["zip", "rar", "7z", "tar", "gz", "bz2"],
        "code": ["py", "js", "html", "css", "java", "cpp", "c", "php", "rb", "go"],
        "executable": ["exe", "msi", "dmg", "pkg", "deb", "rpm"],
        "font": ["ttf", "otf", "woff", "woff2", "eot"]
    }

    async def execute(
        self,
        analysis_result: Optional[Dict[str, Any]] = None,
        strategy: str = "smart",
        target_path: Optional[str] = None,
        custom_rules: Optional[Dict] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """执行文件分类"""
        try:
            # 如果没有提供分析结果，返回错误
            if analysis_result is None:
                return self.fail_response("缺少必需的分析结果参数")

            if strategy == "smart":
                classification_plan = await self._smart_classification(analysis_result)
            elif strategy == "by_type":
                classification_plan = await self._classify_by_type(analysis_result)
            elif strategy == "by_date":
                classification_plan = await self._classify_by_date(analysis_result)
            elif strategy == "by_size":
                classification_plan = await self._classify_by_size(analysis_result)
            elif strategy == "by_usage":
                classification_plan = await self._classify_by_usage(analysis_result)
            else:
                return self.fail_response(f"不支持的分类策略: {strategy}")

            # 应用自定义规则
            if custom_rules:
                classification_plan = await self._apply_custom_rules(
                    classification_plan, custom_rules
                )

            return self.success_response(classification_plan)

        except Exception as e:
            return self.fail_response(f"文件分类失败: {str(e)}")

    async def _smart_classification(self, analysis_result: Dict) -> Dict[str, Any]:
        """智能分类策略"""
        plan = {
            "strategy": "smart",
            "directories": {},
            "file_moves": [],
            "summary": {}
        }

        files = analysis_result.get("files", [])
        file_types = analysis_result.get("file_types", {})

        # 创建主要分类目录
        main_categories = {
            "文档": ["document", "spreadsheet", "presentation"],
            "媒体": ["image", "video", "audio"],
            "程序": ["code", "executable"],
            "压缩包": ["archive"],
            "字体": ["font"],
            "其他": ["other", "unknown"]
        }

        for category, types in main_categories.items():
            plan["directories"][category] = {
                "path": f"{category}/",
                "description": f"{category}文件",
                "file_types": types
            }

        # 为每个文件分配目标目录
        for file_info in files:
            file_type = file_info.get("type", "unknown")
            file_name = file_info.get("name", "")
            file_path = file_info.get("path", "")

            # 确定目标目录
            target_dir = self._determine_target_directory(file_type, file_name)

            # 生成新的文件路径
            new_path = f"{target_dir}/{file_name}"

            plan["file_moves"].append({
                "source": file_path,
                "destination": new_path,
                "file_type": file_type,
                "reason": f"按类型分类到{target_dir}"
            })

        # 生成摘要
        plan["summary"] = {
            "total_files": len(files),
            "categories": len(main_categories),
            "strategy": "智能分类"
        }

        return plan

    async def _classify_by_type(self, analysis_result: Dict) -> Dict[str, Any]:
        """按文件类型分类"""
        plan = {
            "strategy": "by_type",
            "directories": {},
            "file_moves": [],
            "summary": {}
        }

        files = analysis_result.get("files", [])
        file_types = analysis_result.get("file_types", {})

        # 为每种文件类型创建目录
        for file_type, count in file_types.items():
            type_name = self._get_type_display_name(file_type)
            plan["directories"][type_name] = {
                "path": f"{type_name}/",
                "description": f"{type_name}文件 ({count}个)",
                "file_types": [file_type]
            }

        # 分配文件
        for file_info in files:
            file_type = file_info.get("type", "unknown")
            file_name = file_info.get("name", "")
            file_path = file_info.get("path", "")

            type_name = self._get_type_display_name(file_type)
            new_path = f"{type_name}/{file_name}"

            plan["file_moves"].append({
                "source": file_path,
                "destination": new_path,
                "file_type": file_type,
                "reason": f"按类型分类到{type_name}"
            })

        plan["summary"] = {
            "total_files": len(files),
            "categories": len(file_types),
            "strategy": "按类型分类"
        }

        return plan

    async def _classify_by_date(self, analysis_result: Dict) -> Dict[str, Any]:
        """按日期分类"""
        plan = {
            "strategy": "by_date",
            "directories": {},
            "file_moves": [],
            "summary": {}
        }

        files = analysis_result.get("files", [])
        date_stats = analysis_result.get("date_distribution", {})

        # 按年份和月份创建目录结构
        for date_str in date_stats.keys():
            year, month, day = date_str.split("-")
            year_month = f"{year}-{month}"

            if year_month not in plan["directories"]:
                plan["directories"][year_month] = {
                    "path": f"{year}/{month}/",
                    "description": f"{year}年{month}月",
                    "file_types": []
                }

        # 分配文件
        for file_info in files:
            created_date = file_info.get("created_date", "")
            file_name = file_info.get("name", "")
            file_path = file_info.get("path", "")

            if created_date:
                year, month, day = created_date.split("-")
                new_path = f"{year}/{month}/{file_name}"

                plan["file_moves"].append({
                    "source": file_path,
                    "destination": new_path,
                    "file_type": file_info.get("type", "unknown"),
                    "reason": f"按创建日期分类到{year}年{month}月"
                })

        plan["summary"] = {
            "total_files": len(files),
            "categories": len(plan["directories"]),
            "strategy": "按日期分类"
        }

        return plan

    async def _classify_by_size(self, analysis_result: Dict) -> Dict[str, Any]:
        """按文件大小分类"""
        plan = {
            "strategy": "by_size",
            "directories": {},
            "file_moves": [],
            "summary": {}
        }

        files = analysis_result.get("files", [])

        # 定义大小分类
        size_categories = {
            "小文件": (0, 1024 * 1024),  # 0-1MB
            "中等文件": (1024 * 1024, 10 * 1024 * 1024),  # 1-10MB
            "大文件": (10 * 1024 * 1024, 100 * 1024 * 1024),  # 10-100MB
            "超大文件": (100 * 1024 * 1024, float('inf'))  # >100MB
        }

        for category, (min_size, max_size) in size_categories.items():
            plan["directories"][category] = {
                "path": f"{category}/",
                "description": f"{category} ({min_size//1024//1024}MB-{max_size//1024//1024 if max_size != float('inf') else '∞'}MB)",
                "file_types": []
            }

        # 分配文件
        for file_info in files:
            file_size = file_info.get("size", 0)
            file_name = file_info.get("name", "")
            file_path = file_info.get("path", "")

            # 确定大小分类
            for category, (min_size, max_size) in size_categories.items():
                if min_size <= file_size < max_size:
                    new_path = f"{category}/{file_name}"

                    plan["file_moves"].append({
                        "source": file_path,
                        "destination": new_path,
                        "file_type": file_info.get("type", "unknown"),
                        "reason": f"按大小分类到{category}"
                    })
                    break

        plan["summary"] = {
            "total_files": len(files),
            "categories": len(size_categories),
            "strategy": "按大小分类"
        }

        return plan

    async def _classify_by_usage(self, analysis_result: Dict) -> Dict[str, Any]:
        """按用途分类"""
        plan = {
            "strategy": "by_usage",
            "directories": {},
            "file_moves": [],
            "summary": {}
        }

        files = analysis_result.get("files", [])

        # 定义用途分类
        usage_categories = {
            "工作文档": ["document", "spreadsheet", "presentation"],
            "个人照片": ["image"],
            "视频文件": ["video"],
            "音乐文件": ["audio"],
            "开发项目": ["code"],
            "安装程序": ["executable"],
            "压缩文件": ["archive"],
            "其他文件": ["other", "unknown", "font"]
        }

        for category, types in usage_categories.items():
            plan["directories"][category] = {
                "path": f"{category}/",
                "description": f"{category}",
                "file_types": types
            }

        # 分配文件
        for file_info in files:
            file_type = file_info.get("type", "unknown")
            file_name = file_info.get("name", "")
            file_path = file_info.get("path", "")

            # 确定用途分类
            for category, types in usage_categories.items():
                if file_type in types:
                    new_path = f"{category}/{file_name}"

                    plan["file_moves"].append({
                        "source": file_path,
                        "destination": new_path,
                        "file_type": file_type,
                        "reason": f"按用途分类到{category}"
                    })
                    break

        plan["summary"] = {
            "total_files": len(files),
            "categories": len(usage_categories),
            "strategy": "按用途分类"
        }

        return plan

    def _determine_target_directory(self, file_type: str, file_name: str) -> str:
        """确定文件的目标目录"""
        type_mapping = {
            "image": "媒体/图片",
            "video": "媒体/视频",
            "audio": "媒体/音频",
            "document": "文档/文档",
            "spreadsheet": "文档/表格",
            "presentation": "文档/演示",
            "code": "程序/代码",
            "executable": "程序/可执行文件",
            "archive": "压缩包",
            "font": "字体",
            "other": "其他",
            "unknown": "其他"
        }

        return type_mapping.get(file_type, "其他")

    def _get_type_display_name(self, file_type: str) -> str:
        """获取文件类型的显示名称"""
        type_names = {
            "image": "图片",
            "video": "视频",
            "audio": "音频",
            "document": "文档",
            "spreadsheet": "表格",
            "presentation": "演示",
            "code": "代码",
            "executable": "可执行文件",
            "archive": "压缩包",
            "font": "字体",
            "other": "其他",
            "unknown": "未知"
        }

        return type_names.get(file_type, "其他")

    async def _apply_custom_rules(
        self,
        plan: Dict[str, Any],
        custom_rules: Dict[str, Any]
    ) -> Dict[str, Any]:
        """应用自定义分类规则"""
        # 这里可以实现自定义规则逻辑
        # 例如：特定文件名模式、特定扩展名等
        return plan
    
    async def classify_files(self, analysis_result: Dict, strategy: str = "smart", target_path: Optional[str] = None) -> Dict[str, Any]:
        """简化的分类方法"""
        try:
            result = await self.execute(
                analysis_result=analysis_result,
                strategy=strategy,
                target_path=target_path
            )
            if result.get("success"):
                return result.get("data", {})
            else:
                return {"error": result.get("message", "分类失败")}
        except Exception as e:
            return {"error": f"分类方法失败: {str(e)}"}
