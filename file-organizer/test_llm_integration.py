#!/usr/bin/env python3
"""
测试 LLM 集成功能
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from llm_client import analyze_organization_request, create_llm_client
from llm_strategy_selector import get_smart_strategy


async def test_llm_connection():
    """测试LLM连接"""
    print("🔗 测试 LLM 连接...")
    
    try:
        async with await create_llm_client() as client:
            # 简单测试
            messages = [
                {"role": "system", "content": "你是一个助手。"},
                {"role": "user", "content": "请说'连接成功'"}
            ]
            
            result = await client.chat_completion(messages)
            
            if result["success"]:
                print("✅ LLM 连接成功")
                print(f"📝 响应: {result['content']}")
                return True
            else:
                print(f"❌ LLM 连接失败: {result['error']}")
                return False
    except Exception as e:
        print(f"❌ 连接异常: {e}")
        return False


async def test_strategy_analysis():
    """测试策略分析"""
    print("\n🧠 测试策略分析...")
    
    test_cases = [
        "请帮我整理下载文件夹，里面有很多文档和图片",
        "我想按时间整理我的照片",
        "我的硬盘空间不够了，需要整理大文件",
        "请帮我整理工作文档，按项目分类"
    ]
    
    for i, test_input in enumerate(test_cases, 1):
        print(f"\n📝 测试用例 {i}: {test_input}")
        print("-" * 50)
        
        try:
            result = await get_smart_strategy(test_input)
            
            print(f"✅ 推荐策略: {result['recommended_strategy']}")
            print(f"📊 置信度: {result['confidence']:.2f}")
            print(f"💡 推荐理由: {result['reasoning']}")
            
            if result.get("llm_analysis"):
                print("🤖 使用AI模型分析")
            else:
                print("📋 使用规则匹配")
            
            if result.get("alternative_strategies"):
                print("🔄 备选策略:")
                for alt in result["alternative_strategies"]:
                    print(f"   • {alt.get('strategy', alt.get('name', '未知'))} (置信度: {alt.get('confidence', 0):.2f})")
            
        except Exception as e:
            print(f"❌ 分析失败: {e}")


async def test_file_content_analysis():
    """测试文件内容分析"""
    print("\n📄 测试文件内容分析...")
    
    try:
        from llm_client import analyze_file_content
        
        # 模拟文件分析
        test_files = [
            ("C:/Users/Documents/report.pdf", "PDF文档"),
            ("C:/Users/Pictures/vacation.jpg", "图片文件"),
            ("C:/Users/Code/project.py", "Python代码")
        ]
        
        for file_path, file_type in test_files:
            print(f"\n📁 分析文件: {file_path}")
            print("-" * 30)
            
            try:
                result = await analyze_file_content(file_path, file_type)
                
                if result["success"]:
                    print("✅ 分析成功")
                    print(f"📝 响应: {result['content']}")
                else:
                    print(f"❌ 分析失败: {result['error']}")
                    
            except Exception as e:
                print(f"❌ 分析异常: {e}")
                
    except ImportError as e:
        print(f"⚠️ 跳过文件内容分析测试: {e}")


async def test_organization_plan():
    """测试整理计划生成"""
    print("\n📋 测试整理计划生成...")
    
    try:
        from llm_client import generate_organization_plan
        
        # 模拟文件分析结果
        file_analysis = {
            "total_files": 50,
            "file_types": {
                "image": 20,
                "document": 15,
                "video": 10,
                "audio": 5
            },
            "total_size_mb": 1024,
            "files": [
                {"name": "report.pdf", "type": "document", "size": 2048000},
                {"name": "photo.jpg", "type": "image", "size": 1024000}
            ]
        }
        
        user_preferences = {
            "strategy": "smart",
            "backup_enabled": True,
            "create_subdirectories": True
        }
        
        print("📊 文件分析结果:")
        print(f"   总文件数: {file_analysis['total_files']}")
        print(f"   总大小: {file_analysis['total_size_mb']} MB")
        print(f"   文件类型: {file_analysis['file_types']}")
        
        result = await generate_organization_plan(file_analysis, user_preferences)
        
        if result["success"]:
            print("✅ 计划生成成功")
            print(f"📝 响应: {result['content']}")
        else:
            print(f"❌ 计划生成失败: {result['error']}")
            
    except Exception as e:
        print(f"❌ 计划生成异常: {e}")


async def main():
    """主测试函数"""
    print("🚀 LLM 集成功能测试")
    print("=" * 60)
    
    # 测试连接
    connection_ok = await test_llm_connection()
    
    if not connection_ok:
        print("\n❌ LLM 连接失败，请检查配置")
        return
    
    # 测试策略分析
    await test_strategy_analysis()
    
    # 测试文件内容分析
    await test_file_content_analysis()
    
    # 测试整理计划生成
    await test_organization_plan()
    
    print("\n✅ 测试完成!")


if __name__ == "__main__":
    asyncio.run(main())
