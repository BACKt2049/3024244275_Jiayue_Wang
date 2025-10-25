#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试测试脚本
"""

import requests
import json

def test_health():
    """测试健康检查"""
    print("🔍 测试健康检查...")
    try:
        response = requests.get('http://127.0.0.1:5000/api/health')
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ 健康检查失败: {e}")
        return False

def test_path():
    """测试路径检查"""
    print("\n🔍 测试路径检查...")
    test_paths = [
        "C:\\Users\\Lenovo\\Desktop\\casual_feelings",
        "C:\\Users\\Lenovo\\Desktop",
        "C:\\Users\\Lenovo"
    ]
    
    for path in test_paths:
        print(f"\n测试路径: {path}")
        try:
            response = requests.post(
                'http://127.0.0.1:5000/api/test-path',
                json={'target_path': path},
                headers={'Content-Type': 'application/json'}
            )
            print(f"状态码: {response.status_code}")
            data = response.json()
            print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
        except Exception as e:
            print(f"❌ 测试失败: {e}")

def test_run_main():
    """测试运行main.py"""
    print("\n🔍 测试运行main.py...")
    try:
        response = requests.post(
            'http://127.0.0.1:5000/api/run-main',
            json={
                'target_path': 'C:\\Users\\Lenovo\\Desktop\\casual_feelings',
                'strategy': 'ai_tools',
                'prompt': '智能整理文件',
                'backup': True,
                'dry_run': True  # 使用预览模式
            },
            headers={'Content-Type': 'application/json'},
            timeout=60
        )
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def main():
    """主函数"""
    print("🧪 调试测试脚本")
    print("=" * 30)
    
    # 测试健康检查
    if test_health():
        # 测试路径检查
        test_path()
        
        # 测试运行main.py
        test_run_main()
    else:
        print("❌ 服务器未运行，请先启动服务器")

if __name__ == "__main__":
    main()
