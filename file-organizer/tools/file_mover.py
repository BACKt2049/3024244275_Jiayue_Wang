"""
文件移动工具 - 执行文件移动和重命名操作
"""

import shutil
from pathlib import Path
from typing import Dict, List, Optional, Any, ClassVar
from datetime import datetime

from .base_tool import BaseTool


class FileMover(BaseTool):
    """文件移动工具 - 执行文件移动和重命名操作"""

    name: str = "file_mover"
    description: str = """文件移动工具，支持以下操作：
    - 移动文件到指定目录
    - 重命名文件
    - 创建目录结构
    - 备份文件
    - 批量操作"""

    parameters: dict = {
        "type": "object",
        "properties": {
            "plan": {
                "type": "object",
                "description": "整理计划"
            },
            "backup": {
                "type": "boolean",
                "description": "是否创建备份",
                "default": True
            },
            "target_path": {
                "type": "string",
                "description": "目标整理目录"
            },
            "dry_run": {
                "type": "boolean",
                "description": "预览模式，不实际执行操作",
                "default": False
            }
        },
        "required": ["plan"]
    }

    async def execute(
        self,
        plan: Dict[str, Any],
        backup: bool = True,
        target_path: Optional[str] = None,
        dry_run: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """执行文件移动操作"""
        try:
            if dry_run:
                return await self._preview_operations(plan, target_path)

            # 创建备份
            if backup:
                backup_path = await self._create_backup(plan, target_path)
                if backup_path:
                    plan["backup_path"] = backup_path

            # 执行移动操作
            results = await self._execute_moves(plan, target_path)

            return self.success_response(results)

        except Exception as e:
            return self.fail_response(f"文件移动失败: {str(e)}")

    async def _preview_operations(
        self,
        plan: Dict[str, Any],
        target_path: Optional[str]
    ) -> Dict[str, Any]:
        """预览操作结果"""
        preview = {
            "mode": "preview",
            "operations": [],
            "directories_to_create": [],
            "files_to_move": [],
            "summary": {}
        }

        # 预览目录创建
        directories = plan.get("directories", {})
        for dir_name, dir_info in directories.items():
            preview["directories_to_create"].append({
                "name": dir_name,
                "path": dir_info.get("path", ""),
                "description": dir_info.get("description", "")
            })

        # 预览文件移动
        file_moves = plan.get("file_moves", [])
        for move in file_moves:
            preview["files_to_move"].append({
                "source": move.get("source", ""),
                "destination": move.get("destination", ""),
                "reason": move.get("reason", ""),
                "file_type": move.get("file_type", "")
            })

        # 生成摘要
        preview["summary"] = {
            "total_operations": len(file_moves),
            "directories_to_create": len(directories),
            "files_to_move": len(file_moves),
            "strategy": plan.get("strategy", "unknown")
        }

        return preview

    async def _create_backup(
        self,
        plan: Dict[str, Any],
        target_path: Optional[str]
    ) -> Optional[str]:
        """创建备份"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            if target_path:
                # 在目标目录内创建备份
                backup_dir = Path(target_path) / f"backup_{timestamp}"
            else:
                # 如果没有指定目标路径，使用当前目录
                backup_dir = Path(f"backup_{timestamp}")
            backup_dir.mkdir(parents=True, exist_ok=True)

            # 备份原始文件
            file_moves = plan.get("file_moves", [])
            for move in file_moves:
                source_path = Path(move.get("source", ""))
                if source_path.exists():
                    backup_file_path = backup_dir / source_path.name
                    shutil.copy2(source_path, backup_file_path)

            return str(backup_dir)

        except Exception as e:
            print(f"创建备份失败: {e}")
            return None

    async def _execute_moves(
        self,
        plan: Dict[str, Any],
        target_path: Optional[str]
    ) -> Dict[str, Any]:
        """执行文件移动操作"""
        results = {
            "successful_moves": [],
            "failed_moves": [],
            "created_directories": [],
            "summary": {}
        }

        # 创建目录结构
        directories = plan.get("directories", {})
        for dir_name, dir_info in directories.items():
            try:
                # 确保在目标目录内创建子目录
                if target_path:
                    dir_path = Path(target_path) / dir_info.get("path", "")
                else:
                    # 如果没有指定目标路径，使用源文件的目录作为基础
                    dir_path = Path(dir_info.get("path", ""))
                dir_path.mkdir(parents=True, exist_ok=True)
                results["created_directories"].append({
                    "name": dir_name,
                    "path": str(dir_path),
                    "status": "created"
                })
            except Exception as e:
                results["created_directories"].append({
                    "name": dir_name,
                    "path": dir_info.get("path", ""),
                    "status": "failed",
                    "error": str(e)
                })

        # 执行文件移动
        file_moves = plan.get("file_moves", [])
        for move in file_moves:
            try:
                source_path = Path(move.get("source", ""))
                destination = move.get("destination", "")

                if not source_path.exists():
                    results["failed_moves"].append({
                        "source": str(source_path),
                        "destination": destination,
                        "error": "源文件不存在"
                    })
                    continue

                # 构建完整的目标路径
                if target_path:
                    # 如果指定了目标路径，在目标目录内创建子目录
                    full_destination = Path(target_path) / destination
                else:
                    # 如果没有指定目标路径，使用源文件所在目录作为基础
                    source_dir = source_path.parent
                    full_destination = source_dir / destination

                full_destination.parent.mkdir(parents=True, exist_ok=True)

                # 处理文件名冲突
                if full_destination.exists():
                    full_destination = await self._resolve_name_conflict(full_destination)

                # 移动文件
                shutil.move(str(source_path), str(full_destination))

                results["successful_moves"].append({
                    "source": str(source_path),
                    "destination": str(full_destination),
                    "reason": move.get("reason", ""),
                    "file_type": move.get("file_type", "")
                })

            except Exception as e:
                results["failed_moves"].append({
                    "source": move.get("source", ""),
                    "destination": move.get("destination", ""),
                    "error": str(e)
                })

        # 生成摘要
        results["summary"] = {
            "total_operations": len(file_moves),
            "successful": len(results["successful_moves"]),
            "failed": len(results["failed_moves"]),
            "directories_created": len(results["created_directories"]),
            "strategy": plan.get("strategy", "unknown")
        }

        return results

    async def _resolve_name_conflict(self, file_path: Path) -> Path:
        """解决文件名冲突"""
        if not file_path.exists():
            return file_path

        # 尝试添加数字后缀
        counter = 1
        while True:
            name_parts = file_path.stem, counter, file_path.suffix
            new_name = f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
            new_path = file_path.parent / new_name

            if not new_path.exists():
                return new_path

            counter += 1

            # 防止无限循环
            if counter > 1000:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                name_parts = file_path.stem, timestamp, file_path.suffix
                new_name = f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
                return file_path.parent / new_name

    async def execute_plan(self, plan: Dict, backup: bool = True, target_path: Optional[str] = None) -> Dict[str, Any]:
        """简化的执行计划方法"""
        try:
            result = await self.execute(plan=plan, backup=backup, target_path=target_path)
            if result.get("success"):
                return result.get("data", {})
            else:
                return {"error": result.get("message", "执行失败")}
        except Exception as e:
            return {"error": f"执行计划失败: {str(e)}"}
