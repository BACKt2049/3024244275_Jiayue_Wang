"""
文件清理工具 - 清理不需要的文件
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any, ClassVar
from datetime import datetime, timedelta

from .base_tool import BaseTool


class FileCleaner(BaseTool):
    """文件清理工具 - 清理不需要的文件"""

    name: str = "file_cleaner"
    description: str = """文件清理工具，支持以下清理功能：
    - 清理临时文件
    - 清理空文件
    - 清理重复文件
    - 清理旧文件
    - 清理大文件"""

    parameters: dict = {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "要清理的目录路径"
            },
            "cleanup_types": {
                "type": "array",
                "description": "清理类型列表",
                "items": {
                    "type": "string",
                    "enum": ["temp", "empty", "duplicates", "old", "large"]
                }
            },
            "max_age_days": {
                "type": "integer",
                "description": "最大文件年龄（天）",
                "default": 30
            },
            "max_size_mb": {
                "type": "integer",
                "description": "最大文件大小（MB）",
                "default": 100
            },
            "dry_run": {
                "type": "boolean",
                "description": "预览模式，不实际删除文件",
                "default": True
            }
        },
        "required": ["path"]
    }

    # 临时文件扩展名
    TEMP_EXTENSIONS: ClassVar[set] = {
        '.tmp', '.temp', '.bak', '.backup', '.old', '.orig',
        '.swp', '.swo', '~', '.log', '.cache'
    }

    # 临时文件前缀
    TEMP_PREFIXES: ClassVar[set] = {
        'temp', 'tmp', 'cache', 'backup', 'old'
    }

    async def execute(
        self,
        path: str,
        cleanup_types: List[str] = None,
        max_age_days: int = 30,
        max_size_mb: int = 100,
        dry_run: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """执行文件清理"""
        try:
            target_path = Path(path)
            if not target_path.exists():
                return self.fail_response(f"路径不存在: {path}")

            if cleanup_types is None:
                cleanup_types = ["temp", "empty", "old"]

            results = {
                "cleaned_files": [],
                "failed_operations": [],
                "summary": {}
            }

            # 执行各种清理操作
            for cleanup_type in cleanup_types:
                if cleanup_type == "temp":
                    temp_results = await self._clean_temp_files(target_path, dry_run)
                    results["cleaned_files"].extend(temp_results)
                elif cleanup_type == "empty":
                    empty_results = await self._clean_empty_files(target_path, dry_run)
                    results["cleaned_files"].extend(empty_results)
                elif cleanup_type == "duplicates":
                    duplicate_results = await self._clean_duplicate_files(target_path, dry_run)
                    results["cleaned_files"].extend(duplicate_results)
                elif cleanup_type == "old":
                    old_results = await self._clean_old_files(target_path, max_age_days, dry_run)
                    results["cleaned_files"].extend(old_results)
                elif cleanup_type == "large":
                    large_results = await self._clean_large_files(target_path, max_size_mb, dry_run)
                    results["cleaned_files"].extend(large_results)

            # 生成摘要
            results["summary"] = {
                "total_cleaned": len(results["cleaned_files"]),
                "total_freed_space": sum(f.get("size", 0) for f in results["cleaned_files"]),
                "cleanup_types": cleanup_types,
                "dry_run": dry_run
            }

            return self.success_response(results)

        except Exception as e:
            return self.fail_response(f"文件清理失败: {str(e)}")

    async def _clean_temp_files(self, path: Path, dry_run: bool) -> List[Dict[str, Any]]:
        """清理临时文件"""
        cleaned_files = []

        for file_path in path.rglob("*"):
            if file_path.is_file():
                try:
                    # 检查是否为临时文件
                    if self._is_temp_file(file_path):
                        file_size = file_path.stat().st_size

                        if not dry_run:
                            file_path.unlink()

                        cleaned_files.append({
                            "file": str(file_path),
                            "type": "temp",
                            "size": file_size,
                            "action": "deleted" if not dry_run else "would_delete"
                        })

                except (PermissionError, OSError) as e:
                    continue

        return cleaned_files

    async def _clean_empty_files(self, path: Path, dry_run: bool) -> List[Dict[str, Any]]:
        """清理空文件"""
        cleaned_files = []

        for file_path in path.rglob("*"):
            if file_path.is_file():
                try:
                    if file_path.stat().st_size == 0:
                        if not dry_run:
                            file_path.unlink()

                        cleaned_files.append({
                            "file": str(file_path),
                            "type": "empty",
                            "size": 0,
                            "action": "deleted" if not dry_run else "would_delete"
                        })

                except (PermissionError, OSError):
                    continue

        return cleaned_files

    async def _clean_duplicate_files(self, path: Path, dry_run: bool) -> List[Dict[str, Any]]:
        """清理重复文件（保留第一个）"""
        cleaned_files = []
        file_hashes = {}

        for file_path in path.rglob("*"):
            if file_path.is_file():
                try:
                    file_hash = await self._calculate_file_hash(file_path)

                    if file_hash in file_hashes:
                        # 发现重复文件，删除当前文件
                        file_size = file_path.stat().st_size

                        if not dry_run:
                            file_path.unlink()

                        cleaned_files.append({
                            "file": str(file_path),
                            "type": "duplicate",
                            "size": file_size,
                            "original": str(file_hashes[file_hash]),
                            "action": "deleted" if not dry_run else "would_delete"
                        })
                    else:
                        file_hashes[file_hash] = file_path

                except (PermissionError, OSError):
                    continue

        return cleaned_files

    async def _clean_old_files(self, path: Path, max_age_days: int, dry_run: bool) -> List[Dict[str, Any]]:
        """清理旧文件"""
        cleaned_files = []
        cutoff_date = datetime.now() - timedelta(days=max_age_days)

        for file_path in path.rglob("*"):
            if file_path.is_file():
                try:
                    file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)

                    if file_mtime < cutoff_date:
                        file_size = file_path.stat().st_size

                        if not dry_run:
                            file_path.unlink()

                        cleaned_files.append({
                            "file": str(file_path),
                            "type": "old",
                            "size": file_size,
                            "age_days": (datetime.now() - file_mtime).days,
                            "action": "deleted" if not dry_run else "would_delete"
                        })

                except (PermissionError, OSError):
                    continue

        return cleaned_files

    async def _clean_large_files(self, path: Path, max_size_mb: int, dry_run: bool) -> List[Dict[str, Any]]:
        """清理大文件"""
        cleaned_files = []
        max_size_bytes = max_size_mb * 1024 * 1024

        for file_path in path.rglob("*"):
            if file_path.is_file():
                try:
                    file_size = file_path.stat().st_size

                    if file_size > max_size_bytes:
                        if not dry_run:
                            file_path.unlink()

                        cleaned_files.append({
                            "file": str(file_path),
                            "type": "large",
                            "size": file_size,
                            "size_mb": round(file_size / (1024 * 1024), 2),
                            "action": "deleted" if not dry_run else "would_delete"
                        })

                except (PermissionError, OSError):
                    continue

        return cleaned_files

    def _is_temp_file(self, file_path: Path) -> bool:
        """判断是否为临时文件"""
        # 检查扩展名
        if file_path.suffix.lower() in self.TEMP_EXTENSIONS:
            return True

        # 检查文件名前缀
        name_lower = file_path.name.lower()
        for prefix in self.TEMP_PREFIXES:
            if name_lower.startswith(prefix):
                return True

        # 检查是否在临时目录中
        temp_dirs = ['temp', 'tmp', 'cache', 'backup']
        for part in file_path.parts:
            if part.lower() in temp_dirs:
                return True

        return False

    async def _calculate_file_hash(self, file_path: Path) -> str:
        """计算文件哈希值"""
        import hashlib

        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except (PermissionError, OSError):
            return "unable_to_hash"
