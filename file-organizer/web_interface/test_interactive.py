#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试交互式通信
"""

import subprocess
import sys
from pathlib import Path

def test_interactive_communication():
    """测试交互式通信"""
    print("🧪 测试交互式通信...")
    
    # 项目根目录
    project_root = Path(__file__).parent.parent
    main_py = project_root / "main.py"
    
    # 构建命令
    cmd = [sys.executable, str(main_py)]
    
    # 测试输入
    test_input = "智能整理 C:\\Users\\Lenovo\\Desktop\\casual_feelings\n"
    
    print(f"执行命令: {' '.join(cmd)}")
    print(f"发送输入: {test_input.strip()}")
    
    try:
        # 使用Popen进行交互式通信
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=str(project_root),
            bufsize=0
        )
        
        # 发送输入并获取输出
        stdout, stderr = process.communicate(input=test_input, timeout=60)
        
        print(f"返回码: {process.returncode}")
        print(f"标准输出:\n{stdout}")
        print(f"标准错误:\n{stderr}")
        
        if process.returncode == 0:
            print("✅ 交互式通信成功")
        else:
            print("❌ 交互式通信失败")
            
    except subprocess.TimeoutExpired:
        print("❌ 执行超时")
    except Exception as e:
        print(f"❌ 执行失败: {e}")

def main():
    """主函数"""
    print("🧪 交互式通信测试")
    print("=" * 30)
    test_interactive_communication()

if __name__ == "__main__":
    main()
