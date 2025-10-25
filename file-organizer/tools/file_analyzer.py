"""
文件分析工具 - 分析文件属性和目录结构
"""

import os
import mimetypes
from pathlib import Path
from typing import Dict, List, Optional, Any, ClassVar
from datetime import datetime
import hashlib

from .base_tool import BaseTool


class FileAnalyzer(BaseTool):
    """文件分析工具 - 分析文件属性和目录结构"""

    name: str = "file_analyzer"
    description: str = """分析文件和目录的属性，包括：
    - 文件类型、大小、创建时间
    - 目录结构分析
    - 文件统计信息
    - 重复文件检测"""

    parameters: dict = {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "要分析的目录路径"
            },
            "recursive": {
                "type": "boolean",
                "description": "是否递归分析子目录",
                "default": True
            },
            "include_hidden": {
                "type": "boolean",
                "description": "是否包含隐藏文件",
                "default": False
            },
            "file_types": {
                "type": "array",
                "description": "要分析的文件类型列表",
                "items": {"type": "string"}
            }
        },
        "required": ["path"]
    }

    async def execute(
        self,
        path: str,
        recursive: bool = True,
        include_hidden: bool = False,
        file_types: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """执行文件分析"""
        try:
            target_path = Path(path)
            if not target_path.exists():
                return self.fail_response(f"路径不存在: {path}")

            if not target_path.is_dir():
                return self.fail_response(f"路径不是目录: {path}")

            # 分析文件
            analysis_result = await self._analyze_directory(
                target_path, recursive, include_hidden, file_types
            )

            return self.success_response(analysis_result)

        except Exception as e:
            return self.fail_response(f"文件分析失败: {str(e)}")

    async def _analyze_directory(
        self,
        path: Path,
        recursive: bool,
        include_hidden: bool,
        file_types: Optional[List[str]]
    ) -> Dict[str, Any]:
        """分析目录结构"""
        files_info = []
        directories_info = []
        total_size = 0
        file_type_stats = {}
        date_stats = {}

        # 遍历目录
        if recursive:
            pattern = "**/*"
        else:
            pattern = "*"

        for item_path in path.glob(pattern):
            # 跳过隐藏文件
            if not include_hidden and item_path.name.startswith('.'):
                continue

            # 跳过目录本身
            if item_path == path:
                continue

            try:
                if item_path.is_file():
                    file_info = await self._analyze_file(item_path)
                    files_info.append(file_info)
                    total_size += file_info['size']

                    # 统计文件类型
                    file_type = file_info['type']
                    if file_type not in file_type_stats:
                        file_type_stats[file_type] = 0
                    file_type_stats[file_type] += 1

                    # 统计创建日期
                    create_date = file_info['created_date']
                    if create_date not in date_stats:
                        date_stats[create_date] = 0
                    date_stats[create_date] += 1

                elif item_path.is_dir():
                    dir_info = await self._analyze_directory_info(item_path)
                    directories_info.append(dir_info)

            except (PermissionError, OSError) as e:
                # 跳过无法访问的文件
                continue

        # 生成分析报告
        analysis_result = {
            "path": str(path),
            "total_files": len(files_info),
            "total_directories": len(directories_info),
            "total_size": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "file_types": file_type_stats,
            "date_distribution": date_stats,
            "files": files_info,
            "directories": directories_info,
            "analysis_time": datetime.now().isoformat()
        }

        return analysis_result

    async def _analyze_file(self, file_path: Path) -> Dict[str, Any]:
        """分析单个文件"""
        stat = file_path.stat()

        # 获取MIME类型
        mime_type, _ = mimetypes.guess_type(str(file_path))

        # 计算文件哈希（用于重复文件检测）
        file_hash = await self._calculate_file_hash(file_path)

        return {
            "name": file_path.name,
            "path": str(file_path),
            "size": stat.st_size,
            "type": self._get_file_category(mime_type),
            "mime_type": mime_type or "unknown",
            "extension": file_path.suffix.lower(),
            "created_date": datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d"),
            "modified_date": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d"),
            "accessed_date": datetime.fromtimestamp(stat.st_atime).strftime("%Y-%m-%d"),
            "hash": file_hash,
            "is_hidden": file_path.name.startswith('.'),
            "is_executable": os.access(file_path, os.X_OK)
        }

    async def _analyze_directory_info(self, dir_path: Path) -> Dict[str, Any]:
        """分析目录信息"""
        try:
            # 统计目录中的文件数量
            file_count = sum(1 for _ in dir_path.iterdir() if _.is_file())
            dir_count = sum(1 for _ in dir_path.iterdir() if _.is_dir())

            return {
                "name": dir_path.name,
                "path": str(dir_path),
                "file_count": file_count,
                "directory_count": dir_count,
                "is_hidden": dir_path.name.startswith('.'),
                "created_date": datetime.fromtimestamp(dir_path.stat().st_ctime).strftime("%Y-%m-%d")
            }
        except (PermissionError, OSError):
            return {
                "name": dir_path.name,
                "path": str(dir_path),
                "file_count": 0,
                "directory_count": 0,
                "is_hidden": dir_path.name.startswith('.'),
                "created_date": "unknown",
                "error": "无法访问"
            }

    def _get_file_category(self, mime_type: Optional[str]) -> str:
        """根据MIME类型确定文件分类"""
        if not mime_type:
            return "unknown"

        if mime_type.startswith('image/'):
            return "image"
        elif mime_type.startswith('video/'):
            return "video"
        elif mime_type.startswith('audio/'):
            return "audio"
        elif mime_type.startswith('text/'):
            return "text"
        elif mime_type in ['application/pdf']:
            return "document"
        elif mime_type.startswith('application/'):
            return "application"
        else:
            return "other"

    async def _calculate_file_hash(self, file_path: Path) -> str:
        """计算文件哈希值"""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except (PermissionError, OSError):
            return "unable_to_hash"

    async def analyze(self, path: str, recursive: bool = True) -> Dict[str, Any]:
        """简化的分析方法"""
        try:
            result = await self.execute(path=path, recursive=recursive)
            if result.get("success"):
                return result.get("data", {})
            else:
                return {"error": result.get("message", "分析失败")}
        except Exception as e:
            return {"error": f"分析方法失败: {str(e)}"}
