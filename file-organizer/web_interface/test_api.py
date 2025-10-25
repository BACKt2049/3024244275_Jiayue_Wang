#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试前后端API通信
"""

import requests
import json
import time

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

def test_ai_chat():
    """测试AI对话API"""
    print("\n🔍 测试AI对话API...")
    
    test_messages = [
        "智能整理 C:\\Users\\Lenovo\\Desktop\\casual_feelings",
        "整理我的桌面文件",
        "处理下载文件夹"
    ]
    
    for message in test_messages:
        print(f"\n📤 发送消息: {message}")
        try:
            response = requests.post(
                'http://127.0.0.1:5000/api/ai-chat',
                json={
                    'message': message,
                    'mode': 'ai-chat'
                },
                headers={'Content-Type': 'application/json'}
            )
            
            print(f"状态码: {response.status_code}")
            data = response.json()
            print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
            
            if data.get('action') == 'completed':
                print("✅ 检测到文件整理完成")
            elif data.get('action') == 'error':
                print("❌ 检测到错误")
            else:
                print("ℹ️  普通对话响应")
                
        except Exception as e:
            print(f"❌ 请求失败: {e}")

def test_ai_tools():
    """测试AI工具调用API"""
    print("\n🔍 测试AI工具调用API...")
    
    try:
        response = requests.post(
            'http://127.0.0.1:5000/api/ai-tools',
            json={
                'target_path': 'C:\\Users\\Lenovo\\Desktop\\casual_feelings',
                'task_description': '智能整理文件',
                'create_backup': True,
                'dry_run': False
            },
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
        
        if data.get('success'):
            print("✅ AI工具调用成功")
        else:
            print("❌ AI工具调用失败")
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")

def main():
    """主函数"""
    print("🧪 AI智能文件整理系统 - API测试")
    print("=" * 50)
    
    # 测试健康检查
    if not test_health():
        print("❌ 服务器未运行，请先启动服务器")
        return
    
    # 测试AI对话
    test_ai_chat()
    
    # 等待一下
    time.sleep(2)
    
    # 测试AI工具调用
    test_ai_tools()
    
    print("\n✅ 测试完成")

if __name__ == "__main__":
    main()
