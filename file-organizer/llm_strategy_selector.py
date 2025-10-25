"""
基于大语言模型的智能策略选择器
根据用户描述自动选择最适合的文件整理策略
集成 Moonshot AI Kimi 模型
"""

import re
import json
import asyncio
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from llm_client import analyze_organization_request


class StrategyType(Enum):
    """整理策略类型"""
    SMART = "smart"
    BY_TYPE = "by_type"
    BY_DATE = "by_date"
    BY_SIZE = "by_size"
    BY_USAGE = "by_usage"


@dataclass
class StrategyInfo:
    """策略信息"""
    name: str
    description: str
    keywords: List[str]
    use_cases: List[str]
    confidence: float = 0.0


class LLMStrategySelector:
    """基于大语言模型的策略选择器"""

    def __init__(self):
        """初始化策略选择器"""
        self.strategies = self._initialize_strategies()
        self.context_keywords = self._initialize_context_keywords()

    def _initialize_strategies(self) -> Dict[StrategyType, StrategyInfo]:
        """初始化策略信息"""
        return {
            StrategyType.SMART: StrategyInfo(
                name="智能分类",
                description="根据文件类型和用途进行智能分类，适合大多数场景",
                keywords=["智能", "自动", "推荐", "最佳", "通用", "默认", "一般", "常用"],
                use_cases=["通用整理", "不知道如何分类", "混合文件类型", "日常整理"]
            ),
            StrategyType.BY_TYPE: StrategyInfo(
                name="按类型分类",
                description="严格按照文件扩展名分类，如文档、图片、视频等",
                keywords=["类型", "格式", "扩展名", "文档", "图片", "视频", "音频", "按文件类型"],
                use_cases=["按文件格式分类", "文档整理", "媒体文件整理", "程序文件整理"]
            ),
            StrategyType.BY_DATE: StrategyInfo(
                name="按日期分类",
                description="按文件的创建时间进行分类，按年/月组织",
                keywords=["日期", "时间", "年月", "按时间", "按日期", "时间线", "历史", "按创建时间"],
                use_cases=["按时间整理", "历史文件管理", "项目文件按时间分类", "照片按时间整理"]
            ),
            StrategyType.BY_SIZE: StrategyInfo(
                name="按大小分类",
                description="根据文件大小进行分类，便于存储管理",
                keywords=["大小", "容量", "存储", "按大小", "大文件", "小文件", "存储空间"],
                use_cases=["存储空间管理", "大文件整理", "按文件大小分类", "磁盘空间优化"]
            ),
            StrategyType.BY_USAGE: StrategyInfo(
                name="按用途分类",
                description="根据文件用途进行分类，如工作文档、个人照片等",
                keywords=["用途", "工作", "个人", "项目", "按用途", "工作文档", "个人文件", "项目文件"],
                use_cases=["工作文件整理", "个人文件管理", "项目文件分类", "按用途整理"]
            )
        }

    def _initialize_context_keywords(self) -> Dict[str, List[str]]:
        """初始化上下文关键词"""
        return {
            "文件类型": ["文档", "图片", "视频", "音频", "程序", "代码", "PDF", "Word", "Excel", "PPT"],
            "时间相关": ["最近", "去年", "今年", "月份", "日期", "时间", "历史", "新文件", "旧文件"],
            "大小相关": ["大文件", "小文件", "存储", "空间", "容量", "GB", "MB", "KB"],
            "用途相关": ["工作", "个人", "项目", "学习", "娱乐", "照片", "视频", "音乐", "文档"],
            "紧急程度": ["重要", "紧急", "常用", "临时", "备份", "归档"]
        }

    async def analyze_user_input(self, user_input: str) -> Dict[str, any]:
        """分析用户输入，返回推荐的策略和置信度（使用真实LLM）"""
        try:
            # 使用真实LLM分析用户输入
            llm_result = await analyze_organization_request(user_input)

            if llm_result.get("success"):
                data = llm_result.get("data", {})
                return {
                    "recommended_strategy": data.get("recommended_strategy", "smart"),
                    "confidence": data.get("confidence", 0.7),
                    "reasoning": data.get("reasoning", "基于AI分析推荐"),
                    "alternative_strategies": data.get("alternative_strategies", []),
                    "context_info": data.get("context_analysis", {}),
                    "llm_analysis": True,
                    "raw_response": llm_result.get("raw_response", "")
                }
            else:
                # LLM调用失败，回退到规则匹配
                logger.warning(f"LLM分析失败，使用规则匹配: {llm_result.get('error', '未知错误')}")
                return self._fallback_analysis(user_input)
        except Exception as e:
            logger.error(f"LLM分析异常: {e}")
            return self._fallback_analysis(user_input)

    def _fallback_analysis(self, user_input: str) -> Dict[str, any]:
        """回退分析（规则匹配）"""
        user_input_lower = user_input.lower()

        # 计算每个策略的匹配分数
        strategy_scores = {}
        for strategy_type, strategy_info in self.strategies.items():
            score = self._calculate_strategy_score(user_input_lower, strategy_info)
            strategy_scores[strategy_type] = score

        # 找到最佳策略
        best_strategy = max(strategy_scores.items(), key=lambda x: x[1])
        best_strategy_type, best_score = best_strategy

        # 分析上下文信息
        context_info = self._extract_context_info(user_input_lower)

        # 生成推荐理由
        reasoning = self._generate_reasoning(user_input_lower, best_strategy_type, best_score, context_info)

        return {
            "recommended_strategy": best_strategy_type.value,
            "confidence": best_score,
            "reasoning": reasoning,
            "alternative_strategies": self._get_alternative_strategies(strategy_scores, best_strategy_type),
            "context_info": context_info,
            "all_scores": {k.value: v for k, v in strategy_scores.items()},
            "llm_analysis": False
        }

    def _calculate_strategy_score(self, user_input: str, strategy_info: StrategyInfo) -> float:
        """计算策略匹配分数"""
        score = 0.0

        # 关键词匹配
        for keyword in strategy_info.keywords:
            if keyword in user_input:
                score += 1.0

        # 上下文匹配
        for context_type, keywords in self.context_keywords.items():
            context_matches = sum(1 for keyword in keywords if keyword in user_input)
            if context_matches > 0:
                # 根据上下文类型调整分数
                if context_type == "文件类型" and strategy_info.name == "按类型分类":
                    score += context_matches * 0.5
                elif context_type == "时间相关" and strategy_info.name == "按日期分类":
                    score += context_matches * 0.5
                elif context_type == "大小相关" and strategy_info.name == "按大小分类":
                    score += context_matches * 0.5
                elif context_type == "用途相关" and strategy_info.name == "按用途分类":
                    score += context_matches * 0.5

        # 归一化分数
        max_possible_score = len(strategy_info.keywords) + 2.0
        return min(score / max_possible_score, 1.0) if max_possible_score > 0 else 0.0

    def _extract_context_info(self, user_input: str) -> Dict[str, any]:
        """提取上下文信息"""
        context_info = {
            "file_types_mentioned": [],
            "time_mentioned": False,
            "size_mentioned": False,
            "usage_mentioned": False,
            "urgency_level": "normal"
        }

        # 检测文件类型
        for context_type, keywords in self.context_keywords.items():
            if context_type == "文件类型":
                for keyword in keywords:
                    if keyword in user_input:
                        context_info["file_types_mentioned"].append(keyword)
            elif context_type == "时间相关":
                context_info["time_mentioned"] = any(keyword in user_input for keyword in keywords)
            elif context_type == "大小相关":
                context_info["size_mentioned"] = any(keyword in user_input for keyword in keywords)
            elif context_type == "用途相关":
                context_info["usage_mentioned"] = any(keyword in user_input for keyword in keywords)

        # 检测紧急程度
        urgency_keywords = ["重要", "紧急", "常用", "立即", "马上"]
        if any(keyword in user_input for keyword in urgency_keywords):
            context_info["urgency_level"] = "high"

        return context_info

    def _generate_reasoning(self, user_input: str, strategy_type: StrategyType, score: float, context_info: Dict) -> str:
        """生成推荐理由"""
        strategy_info = self.strategies[strategy_type]

        reasoning_parts = []

        # 基于匹配的关键词
        matched_keywords = [kw for kw in strategy_info.keywords if kw in user_input]
        if matched_keywords:
            reasoning_parts.append(f"检测到关键词: {', '.join(matched_keywords)}")

        # 基于上下文信息
        if context_info["file_types_mentioned"]:
            reasoning_parts.append(f"提到了文件类型: {', '.join(context_info['file_types_mentioned'])}")

        if context_info["time_mentioned"]:
            reasoning_parts.append("提到了时间相关信息")

        if context_info["size_mentioned"]:
            reasoning_parts.append("提到了文件大小相关信息")

        if context_info["usage_mentioned"]:
            reasoning_parts.append("提到了文件用途相关信息")

        # 基于置信度
        if score > 0.7:
            confidence_level = "高"
        elif score > 0.4:
            confidence_level = "中"
        else:
            confidence_level = "低"

        reasoning_parts.append(f"置信度: {confidence_level} ({score:.2f})")

        return f"推荐使用 {strategy_info.name} 策略。理由: {'; '.join(reasoning_parts)}"

    def _get_alternative_strategies(self, strategy_scores: Dict[StrategyType, float], best_strategy: StrategyType) -> List[Dict[str, any]]:
        """获取备选策略"""
        alternatives = []
        sorted_strategies = sorted(strategy_scores.items(), key=lambda x: x[1], reverse=True)

        for strategy_type, score in sorted_strategies[1:4]:  # 取前3个备选
            if score > 0.1:  # 只显示有一定置信度的备选
                strategy_info = self.strategies[strategy_type]
                alternatives.append({
                    "strategy": strategy_type.value,
                    "name": strategy_info.name,
                    "confidence": score,
                    "description": strategy_info.description
                })

        return alternatives

    def get_strategy_recommendation(self, user_input: str) -> Dict[str, any]:
        """获取策略推荐（主要接口）"""
        return self.analyze_user_input(user_input)

    def explain_strategy(self, strategy: str) -> str:
        """解释策略详情"""
        strategy_type = StrategyType(strategy)
        strategy_info = self.strategies[strategy_type]

        explanation = f"""
📋 {strategy_info.name} 策略详解

🎯 功能描述:
{strategy_info.description}

🔍 适用场景:
{chr(10).join(f"• {use_case}" for use_case in strategy_info.use_cases)}

💡 关键词:
{', '.join(strategy_info.keywords)}

📊 整理效果:
{self._get_strategy_example(strategy_type)}
        """

        return explanation.strip()

    def _get_strategy_example(self, strategy_type: StrategyType) -> str:
        """获取策略示例"""
        examples = {
            StrategyType.SMART: """
整理后的目录结构:
├── 文档/
│   ├── 文档/
│   ├── 表格/
│   └── 演示/
├── 媒体/
│   ├── 图片/
│   ├── 视频/
│   └── 音频/
├── 程序/
│   ├── 代码/
│   └── 可执行文件/
└── 其他/
            """,
            StrategyType.BY_TYPE: """
整理后的目录结构:
├── 图片/
├── 视频/
├── 音频/
├── 文档/
├── 代码/
└── 其他/
            """,
            StrategyType.BY_DATE: """
整理后的目录结构:
├── 2024/
│   ├── 01/
│   ├── 02/
│   └── 03/
├── 2023/
│   ├── 12/
│   └── 11/
            """,
            StrategyType.BY_SIZE: """
整理后的目录结构:
├── 小文件/
├── 中等文件/
├── 大文件/
└── 超大文件/
            """,
            StrategyType.BY_USAGE: """
整理后的目录结构:
├── 工作文档/
├── 个人照片/
├── 视频文件/
├── 音乐文件/
├── 开发项目/
└── 其他文件/
            """
        }

        return examples.get(strategy_type, "暂无示例").strip()


# 全局策略选择器实例
strategy_selector = LLMStrategySelector()


async def get_smart_strategy(user_input: str) -> Dict[str, any]:
    """获取智能策略推荐（便捷函数）"""
    return await strategy_selector.analyze_user_input(user_input)


def explain_strategy(strategy: str) -> str:
    """解释策略（便捷函数）"""
    return strategy_selector.explain_strategy(strategy)

