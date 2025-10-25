#!/usr/bin/env python3
"""
测试路径提取功能
验证从用户输入中正确提取目标路径
"""

import re
from pathlib import Path


def test_path_extraction():
    """测试路径提取功能"""
    print("🧪 测试路径提取功能")
    print("=" * 50)
    
    # 测试用例
    test_cases = [
        {
            "input": "智能整理C:\\Users\\Lenovo\\Desktop\\casual_feelings",
            "expected": "C:\\Users\\Lenovo\\Desktop\\casual_feelings",
            "description": "Windows绝对路径"
        },
        {
            "input": "整理 C:/Users/Lenovo/Desktop/casual_feelings",
            "expected": "C:/Users/Lenovo/Desktop/casual_feelings",
            "description": "Unix风格路径"
        },
        {
            "input": "处理 C:\\Users\\Lenovo\\Desktop\\casual_feelings 提供备份",
            "expected": "C:\\Users\\Lenovo\\Desktop\\casual_feelings",
            "description": "带额外文本的路径"
        },
        {
            "input": "分析 C:\\Users\\Lenovo\\Desktop\\casual_feelings",
            "expected": "C:\\Users\\Lenovo\\Desktop\\casual_feelings",
            "description": "分析命令"
        },
        {
            "input": "帮我整理下载文件夹",
            "expected": None,
            "description": "无具体路径"
        }
    ]
    
    # 路径提取模式
    patterns = [
        r'(?:整理|处理|分析)\s+([^\s]+)',  # 原有模式
        r'([A-Za-z]:[^\s]*)',  # Windows绝对路径
        r'([A-Za-z]:[^\\s]*)',  # Windows路径（转义）
        r'([/][^\s]*)',  # Unix绝对路径
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['description']}")
        print(f"   输入: {test_case['input']}")
        print(f"   期望: {test_case['expected']}")
        
        extracted_path = None
        
        # 尝试多种模式提取路径
        for pattern in patterns:
            match = re.search(pattern, test_case['input'])
            if match:
                extracted_path = match.group(1)
                print(f"   匹配模式: {pattern}")
                print(f"   提取结果: {extracted_path}")
                break
        
        # 验证结果
        if extracted_path == test_case['expected']:
            print("   ✅ 提取成功")
        else:
            print(f"   ❌ 提取失败，期望: {test_case['expected']}, 实际: {extracted_path}")
        
        print("-" * 40)


def test_improved_extraction():
    """测试改进的路径提取功能"""
    print("\n🔧 测试改进的路径提取功能")
    print("=" * 50)
    
    test_inputs = [
        "智能整理C:\\Users\\Lenovo\\Desktop\\casual_feelings",
        "整理 C:/Users/Lenovo/Desktop/casual_feelings",
        "处理 C:\\Users\\Lenovo\\Desktop\\casual_feelings 提供备份",
        "分析 C:\\Users\\Lenovo\\Desktop\\casual_feelings",
        "帮我整理下载文件夹",
        "整理我的照片文件夹",
        "处理桌面文件",
    ]
    
    for input_text in test_inputs:
        print(f"\n输入: {input_text}")
        
        # 改进的路径提取逻辑
        patterns = [
            r'(?:整理|处理|分析)\s+([^\s]+)',  # 原有模式
            r'([A-Za-z]:[^\s]*)',  # Windows绝对路径
            r'([A-Za-z]:[^\\s]*)',  # Windows路径（转义）
            r'([/][^\s]*)',  # Unix绝对路径
        ]
        
        extracted_path = None
        for pattern in patterns:
            match = re.search(pattern, input_text)
            if match:
                extracted_path = match.group(1)
                print(f"   匹配模式: {pattern}")
                print(f"   提取路径: {extracted_path}")
                
                # 验证路径是否存在
                if Path(extracted_path).exists():
                    print("   ✅ 路径存在，提取成功")
                else:
                    print("   ⚠️ 路径不存在，但提取成功")
                break
        
        if not extracted_path:
            print("   ❌ 未提取到路径")


def main():
    """主测试函数"""
    print("🧪 路径提取功能测试")
    print("=" * 60)
    print("本测试验证从用户输入中正确提取目标路径")
    print("=" * 60)
    
    # 测试基本路径提取
    test_path_extraction()
    
    # 测试改进的路径提取
    test_improved_extraction()
    
    print("\n🎉 测试完成!")
    print("\n💡 提示:")
    print("   • 路径提取应该支持多种格式")
    print("   • 应该验证路径是否存在")
    print("   • 应该处理各种用户输入格式")


if __name__ == "__main__":
    main()
