"""
简化的工具基类
"""

from typing import Dict, Any, Optional
from abc import ABC, abstractmethod


class BaseTool(ABC):
    """工具基类"""
    
    name: str = ""
    description: str = ""
    
    def success_response(self, data: Any, message: str = "操作成功") -> Dict[str, Any]:
        """成功响应"""
        return {
            "success": True,
            "message": message,
            "data": data
        }
    
    def fail_response(self, message: str, error_code: str = "UNKNOWN_ERROR") -> Dict[str, Any]:
        """失败响应"""
        return {
            "success": False,
            "message": message,
            "error_code": error_code,
            "data": None
        }
    
    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """执行工具操作"""
        pass

