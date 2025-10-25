"""
重复文件检测工具 - 检测和处理重复文件
"""

import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, ClassVar
from collections import defaultdict

from .base_tool import BaseTool


class DuplicateDetector(BaseTool):
    """重复文件检测工具 - 检测和处理重复文件"""

    name: str = "duplicate_detector"
    description: str = """重复文件检测工具，支持以下功能：
    - 基于文件哈希的重复检测
    - 基于文件名的重复检测
    - 基于文件大小的重复检测
    - 重复文件处理建议"""

    parameters: dict = {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "要检测的目录路径"
            },
            "method": {
                "type": "string",
                "description": "检测方法: hash, name, size, all",
                "default": "hash"
            },
            "min_size": {
                "type": "integer",
                "description": "最小文件大小（字节），小于此大小的文件不检测",
                "default": 1024
            },
            "action": {
                "type": "string",
                "description": "处理动作: report, delete, move",
                "default": "report"
            }
        },
        "required": ["path"]
    }

    async def execute(
        self,
        path: str,
        method: str = "hash",
        min_size: int = 1024,
        action: str = "report",
        **kwargs
    ) -> Dict[str, Any]:
        """执行重复文件检测"""
        try:
            target_path = Path(path)
            if not target_path.exists():
                return self.fail_response(f"路径不存在: {path}")

            # 检测重复文件
            if method == "hash":
                duplicates = await self._detect_by_hash(target_path, min_size)
            elif method == "name":
                duplicates = await self._detect_by_name(target_path)
            elif method == "size":
                duplicates = await self._detect_by_size(target_path, min_size)
            elif method == "all":
                duplicates = await self._detect_all_methods(target_path, min_size)
            else:
                return self.fail_response(f"不支持的检测方法: {method}")

            # 处理重复文件
            if action == "delete":
                results = await self._delete_duplicates(duplicates)
            elif action == "move":
                results = await self._move_duplicates(duplicates)
            else:
                results = await self._report_duplicates(duplicates)

            return self.success_response(results)

        except Exception as e:
            return self.fail_response(f"重复文件检测失败: {str(e)}")

    async def _detect_by_hash(self, path: Path, min_size: int) -> Dict[str, List[str]]:
        """基于文件哈希检测重复文件"""
        hash_groups = defaultdict(list)

        for file_path in path.rglob("*"):
            if file_path.is_file() and file_path.stat().st_size >= min_size:
                try:
                    file_hash = await self._calculate_file_hash(file_path)
                    hash_groups[file_hash].append(str(file_path))
                except (PermissionError, OSError):
                    continue

        # 只返回有重复的组
        return {hash_val: files for hash_val, files in hash_groups.items() if len(files) > 1}

    async def _detect_by_name(self, path: Path) -> Dict[str, List[str]]:
        """基于文件名检测重复文件"""
        name_groups = defaultdict(list)

        for file_path in path.rglob("*"):
            if file_path.is_file():
                name_groups[file_path.name].append(str(file_path))

        # 只返回有重复的组
        return {name: files for name, files in name_groups.items() if len(files) > 1}

    async def _detect_by_size(self, path: Path, min_size: int) -> Dict[str, List[str]]:
        """基于文件大小检测重复文件"""
        size_groups = defaultdict(list)

        for file_path in path.rglob("*"):
            if file_path.is_file():
                try:
                    file_size = file_path.stat().st_size
                    if file_size >= min_size:
                        size_groups[file_size].append(str(file_path))
                except (PermissionError, OSError):
                    continue

        # 只返回有重复的组
        return {str(size): files for size, files in size_groups.items() if len(files) > 1}

    async def _detect_all_methods(self, path: Path, min_size: int) -> Dict[str, Any]:
        """使用所有方法检测重复文件"""
        results = {
            "hash_duplicates": await self._detect_by_hash(path, min_size),
            "name_duplicates": await self._detect_by_name(path),
            "size_duplicates": await self._detect_by_size(path, min_size)
        }

        # 计算统计信息
        total_hash_groups = len(results["hash_duplicates"])
        total_name_groups = len(results["name_duplicates"])
        total_size_groups = len(results["size_duplicates"])

        results["summary"] = {
            "hash_duplicate_groups": total_hash_groups,
            "name_duplicate_groups": total_name_groups,
            "size_duplicate_groups": total_size_groups,
            "total_duplicate_files": sum(len(files) for files in results["hash_duplicates"].values())
        }

        return results

    async def _calculate_file_hash(self, file_path: Path) -> str:
        """计算文件哈希值"""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except (PermissionError, OSError):
            return "unable_to_hash"

    async def _report_duplicates(self, duplicates: Dict[str, List[str]]) -> Dict[str, Any]:
        """生成重复文件报告"""
        report = {
            "duplicate_groups": [],
            "summary": {}
        }

        total_duplicates = 0
        total_wasted_space = 0

        for key, files in duplicates.items():
            if len(files) > 1:
                # 计算浪费的空间（保留一个文件，删除其他）
                try:
                    file_size = Path(files[0]).stat().st_size
                    wasted_space = file_size * (len(files) - 1)
                    total_wasted_space += wasted_space
                except (PermissionError, OSError):
                    wasted_space = 0

                report["duplicate_groups"].append({
                    "key": key,
                    "files": files,
                    "count": len(files),
                    "wasted_space": wasted_space,
                    "wasted_space_mb": round(wasted_space / (1024 * 1024), 2)
                })

                total_duplicates += len(files) - 1

        report["summary"] = {
            "total_duplicate_groups": len(report["duplicate_groups"]),
            "total_duplicate_files": total_duplicates,
            "total_wasted_space": total_wasted_space,
            "total_wasted_space_mb": round(total_wasted_space / (1024 * 1024), 2)
        }

        return report

    async def _delete_duplicates(self, duplicates: Dict[str, List[str]]) -> Dict[str, Any]:
        """删除重复文件（保留第一个）"""
        results = {
            "deleted_files": [],
            "failed_deletions": [],
            "summary": {}
        }

        total_deleted = 0
        total_freed_space = 0

        for key, files in duplicates.items():
            if len(files) > 1:
                # 保留第一个文件，删除其他
                keep_file = files[0]
                delete_files = files[1:]

                for file_path in delete_files:
                    try:
                        file_size = Path(file_path).stat().st_size
                        Path(file_path).unlink()

                        results["deleted_files"].append({
                            "file": file_path,
                            "kept_file": keep_file,
                            "size": file_size
                        })

                        total_deleted += 1
                        total_freed_space += file_size

                    except Exception as e:
                        results["failed_deletions"].append({
                            "file": file_path,
                            "error": str(e)
                        })

        results["summary"] = {
            "total_deleted": total_deleted,
            "total_freed_space": total_freed_space,
            "total_freed_space_mb": round(total_freed_space / (1024 * 1024), 2),
            "failed_deletions": len(results["failed_deletions"])
        }

        return results

    async def _move_duplicates(self, duplicates: Dict[str, List[str]]) -> Dict[str, Any]:
        """移动重复文件到专门目录"""
        results = {
            "moved_files": [],
            "failed_moves": [],
            "summary": {}
        }

        # 创建重复文件目录
        duplicates_dir = Path("duplicates")
        duplicates_dir.mkdir(exist_ok=True)

        total_moved = 0

        for key, files in duplicates.items():
            if len(files) > 1:
                # 保留第一个文件，移动其他到重复文件目录
                keep_file = files[0]
                move_files = files[1:]

                for i, file_path in enumerate(move_files):
                    try:
                        source_path = Path(file_path)
                        # 生成新的文件名
                        new_name = f"{source_path.stem}_duplicate_{i+1}{source_path.suffix}"
                        destination = duplicates_dir / new_name

                        source_path.rename(destination)

                        results["moved_files"].append({
                            "source": file_path,
                            "destination": str(destination),
                            "kept_file": keep_file
                        })

                        total_moved += 1

                    except Exception as e:
                        results["failed_moves"].append({
                            "file": file_path,
                            "error": str(e)
                        })

        results["summary"] = {
            "total_moved": total_moved,
            "duplicates_directory": str(duplicates_dir),
            "failed_moves": len(results["failed_moves"])
        }

        return results
