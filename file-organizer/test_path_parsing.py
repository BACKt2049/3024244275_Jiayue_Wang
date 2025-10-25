#!/usr/bin/env python3
"""
测试路径解析功能
"""

import re

def test_path_parsing():
    """测试路径解析"""
    test_cases = [
        "整理C:\\Users\\Lenovo\\Desktop\\casual_feelings",
        "帮我整理C:\\Users\\Lenovo\\Desktop\\casual_feelings",
        "处理C:\\Users\\Lenovo\\Desktop\\casual_feelings",
        "分析C:\\Users\\Lenovo\\Desktop\\casual_feelings",
        "整理 C:\\Users\\Lenovo\\Desktop\\casual_feelings",
        "帮我整理 C:\\Users\\Lenovo\\Desktop\\casual_feelings"
    ]
    
    print("🧪 测试路径解析功能")
    print("=" * 50)
    
    for i, test_input in enumerate(test_cases, 1):
        print(f"\n📝 测试用例 {i}: {test_input}")
        
        # 旧的正则表达式（有问题）
        old_pattern = r'[整理|处理|分析]\s*([^\s]+)'
        old_match = re.search(old_pattern, test_input)
        
        # 新的正则表达式（修复后）
        new_pattern = r'(?:整理|处理|分析)\s+([^\s]+)'
        new_match = re.search(new_pattern, test_input)
        
        print(f"   旧正则: {old_match.group(1) if old_match else 'None'}")
        print(f"   新正则: {new_match.group(1) if new_match else 'None'}")
        
        if new_match:
            print(f"   ✅ 正确解析: {new_match.group(1)}")
        else:
            print(f"   ❌ 解析失败")
    
    print("\n✅ 路径解析测试完成!")


if __name__ == "__main__":
    test_path_parsing()
