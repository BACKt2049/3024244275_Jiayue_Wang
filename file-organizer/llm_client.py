"""
大语言模型客户端 - 集成 Moonshot AI Kimi 模型
"""

import asyncio
import aiohttp
import json
import logging
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
import toml
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class LLMConfig:
    """LLM配置"""
    model: str
    base_url: str
    api_key: str
    max_tokens: int = 4096
    temperature: float = 0.1
    api_type: str = "moonshot"


class MoonshotLLMClient:
    """Moonshot AI Kimi 模型客户端"""
    
    def __init__(self, config: LLMConfig):
        """初始化客户端"""
        self.config = config
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.session:
            await self.session.close()
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """调用聊天完成API"""
        if not self.session:
            raise RuntimeError("客户端未初始化，请使用 async with 语句")
        
        url = f"{self.config.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": temperature or self.config.temperature,
            "max_tokens": max_tokens or self.config.max_tokens,
            **kwargs
        }
        
        try:
            async with self.session.post(url, headers=headers, json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    return {
                        "success": True,
                        "content": result["choices"][0]["message"]["content"],
                        "usage": result.get("usage", {}),
                        "model": result.get("model", self.config.model)
                    }
                else:
                    error_text = await response.text()
                    return {
                        "success": False,
                        "error": f"API调用失败: {response.status} - {error_text}",
                        "status_code": response.status
                    }
        except Exception as e:
            logger.error(f"LLM API调用异常: {e}")
            return {
                "success": False,
                "error": f"网络错误: {str(e)}"
            }
    
    async def analyze_file_organization_request(self, user_input: str) -> Dict[str, Any]:
        """分析文件整理请求，返回策略推荐"""
        system_prompt = """你是一个专业的文件整理助手。请分析用户的文件整理需求，并推荐最适合的整理策略。

可用的整理策略：
1. smart - 智能分类（推荐）：根据文件类型和用途进行智能分类
2. by_type - 按类型分类：严格按照文件扩展名分类
3. by_date - 按日期分类：按文件的创建时间进行分类
4. by_size - 按大小分类：根据文件大小进行分类
5. by_usage - 按用途分类：根据文件用途进行分类

请分析用户需求，推荐最佳策略，并提供详细的理由说明。"""

        user_prompt = f"""用户需求：{user_input}

请分析这个需求，推荐最适合的整理策略，并说明理由。请以JSON格式返回结果：

{{
    "recommended_strategy": "策略名称",
    "confidence": 0.85,
    "reasoning": "推荐理由",
    "alternative_strategies": [
        {{"strategy": "备选策略", "confidence": 0.7, "reason": "备选理由"}}
    ],
    "context_analysis": {{
        "file_types_mentioned": ["提到的文件类型"],
        "time_mentioned": true/false,
        "size_mentioned": true/false,
        "usage_mentioned": true/false
    }}
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        result = await self.chat_completion(messages)
        
        if result["success"]:
            try:
                # 尝试解析JSON响应
                content = result["content"]
                # 提取JSON部分（如果响应包含其他文本）
                if "```json" in content:
                    json_start = content.find("```json") + 7
                    json_end = content.find("```", json_start)
                    content = content[json_start:json_end].strip()
                elif "{" in content and "}" in content:
                    json_start = content.find("{")
                    json_end = content.rfind("}") + 1
                    content = content[json_start:json_end]
                
                parsed_result = json.loads(content)
                return {
                    "success": True,
                    "data": parsed_result,
                    "raw_response": result["content"]
                }
            except json.JSONDecodeError as e:
                logger.warning(f"JSON解析失败: {e}")
                # 如果JSON解析失败，返回基于文本的分析
                return {
                    "success": True,
                    "data": self._parse_text_response(result["content"]),
                    "raw_response": result["content"]
                }
        else:
            return result
    
    def _parse_text_response(self, content: str) -> Dict[str, Any]:
        """解析文本响应为结构化数据"""
        # 简单的文本解析逻辑
        content_lower = content.lower()
        
        # 提取策略
        strategy = "smart"  # 默认策略
        if "按类型" in content or "by_type" in content_lower:
            strategy = "by_type"
        elif "按日期" in content or "by_date" in content_lower:
            strategy = "by_date"
        elif "按大小" in content or "by_size" in content_lower:
            strategy = "by_size"
        elif "按用途" in content or "by_usage" in content_lower:
            strategy = "by_usage"
        
        return {
            "recommended_strategy": strategy,
            "confidence": 0.7,
            "reasoning": content,
            "alternative_strategies": [],
            "context_analysis": {
                "file_types_mentioned": [],
                "time_mentioned": "时间" in content or "日期" in content,
                "size_mentioned": "大小" in content or "存储" in content,
                "usage_mentioned": "用途" in content or "工作" in content
            }
        }
    
    async def analyze_file_content(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """分析文件内容，提供智能分类建议"""
        system_prompt = """你是一个专业的文件内容分析助手。请分析文件内容，提供智能分类建议。

请根据文件内容分析：
1. 文件的主要用途和类别
2. 建议的目录分类
3. 文件的重要性和优先级
4. 相关的标签和关键词"""

        user_prompt = f"""请分析以下文件：
文件路径: {file_path}
文件类型: {file_type}

请提供详细的分类建议，以JSON格式返回：

{{
    "category": "主要分类",
    "subcategory": "子分类",
    "suggested_directory": "建议目录路径",
    "importance": "high/medium/low",
    "tags": ["标签1", "标签2"],
    "keywords": ["关键词1", "关键词2"],
    "description": "文件描述",
    "organization_suggestion": "整理建议"
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return await self.chat_completion(messages)
    
    async def generate_organization_plan(
        self,
        file_analysis: Dict[str, Any],
        user_preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """生成智能整理计划"""
        system_prompt = """你是一个专业的文件整理规划师。请根据文件分析结果和用户偏好，生成详细的整理计划。

整理计划应包括：
1. 目录结构设计
2. 文件分类规则
3. 重命名建议
4. 优先级排序
5. 风险评估"""

        user_prompt = f"""基于以下文件分析结果，生成整理计划：

文件分析结果：
{json.dumps(file_analysis, ensure_ascii=False, indent=2)}

用户偏好：
{json.dumps(user_preferences or {}, ensure_ascii=False, indent=2)}

请生成详细的整理计划，以JSON格式返回：

{{
    "directory_structure": {{
        "根目录": {{
            "子目录1": "描述",
            "子目录2": "描述"
        }}
    }},
    "file_classification_rules": [
        {{"pattern": "文件模式", "target_directory": "目标目录", "reason": "分类理由"}}
    ],
    "rename_suggestions": [
        {{"original": "原文件名", "suggested": "建议文件名", "reason": "重命名理由"}}
    ],
    "priority_order": ["高优先级文件", "中优先级文件", "低优先级文件"],
    "risk_assessment": {{
        "high_risk_files": ["高风险文件列表"],
        "backup_recommendations": ["备份建议"],
        "safety_measures": ["安全措施"]
    }},
    "execution_steps": [
        "执行步骤1",
        "执行步骤2"
    ]
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return await self.chat_completion(messages)
    
    async def generate_organization_report(
        self,
        before_analysis: Dict[str, Any],
        after_analysis: Dict[str, Any],
        operations_performed: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """生成整理报告"""
        system_prompt = """你是一个专业的文件整理报告生成器。请根据整理前后的对比和操作记录，生成详细的整理报告。

报告应包括：
1. 整理前后对比
2. 操作统计
3. 效果评估
4. 改进建议
5. 用户反馈"""

        user_prompt = f"""请生成文件整理报告：

整理前分析：
{json.dumps(before_analysis, ensure_ascii=False, indent=2)}

整理后分析：
{json.dumps(after_analysis, ensure_ascii=False, indent=2)}

执行的操作：
{json.dumps(operations_performed, ensure_ascii=False, indent=2)}

请生成详细的整理报告，以JSON格式返回：

{{
    "summary": {{
        "total_files_processed": "处理文件总数",
        "files_moved": "移动文件数",
        "files_renamed": "重命名文件数",
        "directories_created": "创建目录数",
        "space_saved_mb": "节省空间(MB)"
    }},
    "before_after_comparison": {{
        "file_count": {{"before": "整理前", "after": "整理后"}},
        "directory_count": {{"before": "整理前", "after": "整理后"}},
        "total_size_mb": {{"before": "整理前", "after": "整理后"}}
    }},
    "organization_effectiveness": {{
        "clarity_score": "清晰度评分(1-10)",
        "accessibility_score": "可访问性评分(1-10)",
        "efficiency_score": "效率评分(1-10)"
    }},
    "improvements_made": [
        "改进点1",
        "改进点2"
    ],
    "recommendations": [
        "建议1",
        "建议2"
    ],
    "user_feedback": "用户反馈模板"
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return await self.chat_completion(messages)


def load_llm_config(config_path: str = "config.toml") -> LLMConfig:
    """从配置文件加载LLM配置"""
    try:
        config_file = Path(config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"配置文件不存在: {config_path}")
        
        config_data = toml.load(config_file)
        llm_config = config_data.get("llm", {})
        
        return LLMConfig(
            model=llm_config.get("model", "kimi-k2-0905-preview"),
            base_url=llm_config.get("base_url", "https://api.moonshot.cn/v1"),
            api_key=llm_config.get("api_key", ""),
            max_tokens=llm_config.get("max_tokens", 4096),
            temperature=llm_config.get("temperature", 0.1),
            api_type=llm_config.get("api_type", "moonshot")
        )
    except Exception as e:
        logger.error(f"加载LLM配置失败: {e}")
        # 返回默认配置
        return LLMConfig(
            model="kimi-k2-0905-preview",
            base_url="https://api.moonshot.cn/v1",
            api_key="",
            max_tokens=4096,
            temperature=0.1,
            api_type="moonshot"
        )


async def create_llm_client(config_path: str = "config.toml") -> MoonshotLLMClient:
    """创建LLM客户端"""
    config = load_llm_config(config_path)
    return MoonshotLLMClient(config)


# 便捷函数
async def analyze_organization_request(user_input: str, config_path: str = "config.toml") -> Dict[str, Any]:
    """分析文件整理请求"""
    async with await create_llm_client(config_path) as client:
        return await client.analyze_file_organization_request(user_input)


async def analyze_file_content(file_path: str, file_type: str, config_path: str = "config.toml") -> Dict[str, Any]:
    """分析文件内容"""
    async with await create_llm_client(config_path) as client:
        return await client.analyze_file_content(file_path, file_type)


async def generate_organization_plan(
    file_analysis: Dict[str, Any],
    user_preferences: Optional[Dict[str, Any]] = None,
    config_path: str = "config.toml"
) -> Dict[str, Any]:
    """生成整理计划"""
    async with await create_llm_client(config_path) as client:
        return await client.generate_organization_plan(file_analysis, user_preferences)


async def generate_organization_report(
    before_analysis: Dict[str, Any],
    after_analysis: Dict[str, Any],
    operations_performed: List[Dict[str, Any]],
    config_path: str = "config.toml"
) -> Dict[str, Any]:
    """生成整理报告"""
    async with await create_llm_client(config_path) as client:
        return await client.generate_organization_report(before_analysis, after_analysis, operations_performed)
