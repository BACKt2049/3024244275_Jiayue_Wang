#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试main.py的交互式输入
"""

import subprocess
import sys
from pathlib import Path

# 项目根目录
project_root = Path(__file__).parent.parent

def test_main_interaction():
    """测试main.py的交互式输入"""
    print("测试main.py交互式输入...")
    
    # 构建命令
    cmd = [sys.executable, str(project_root / "main.py")]
    
    print(f"执行命令: {' '.join(cmd)}")
    
    # 构建输入内容
    user_input = "智能整理 C:\\Users\\Lenovo\\Desktop\\casual_feelings\n"
    
    print(f"发送输入: {user_input.strip()}")
    
    try:
        # 使用Popen进行交互式通信
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=str(project_root),
            bufsize=0,
            universal_newlines=True
        )
        
        # 发送用户输入并等待完成
        stdout, stderr = process.communicate(input=user_input, timeout=60)
        
        print(f"返回码: {process.returncode}")
        print(f"stdout:\n{stdout}")
        print(f"stderr:\n{stderr}")
        
        if process.returncode == 0:
            print("✅ 测试成功")
        else:
            print("❌ 测试失败")
            
    except subprocess.TimeoutExpired:
        print("❌ 执行超时")
        process.kill()
    except Exception as e:
        print(f"❌ 执行失败: {e}")

if __name__ == '__main__':
    test_main_interaction()
