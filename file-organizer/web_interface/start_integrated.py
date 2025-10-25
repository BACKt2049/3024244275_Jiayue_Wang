#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动真正集成main.py的Web服务器
"""

import os
import sys
import subprocess
from pathlib import Path

def check_main_py():
    """检查main.py是否存在"""
    main_py = Path("../main.py")
    if not main_py.exists():
        print("❌ 未找到main.py文件")
        print("请确保在正确的目录中运行此脚本")
        return False
    
    print("✅ 找到main.py文件")
    return True

def test_main_py():
    """测试main.py是否可以运行"""
    print("🧪 测试main.py...")
    try:
        result = subprocess.run([
            sys.executable, "../main.py", "--help"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ main.py可以正常运行")
            return True
        else:
            print(f"❌ main.py运行失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 测试main.py失败: {e}")
        return False

def start_integrated_server():
    """启动集成的Web服务器"""
    print("🚀 启动真正集成main.py的Web服务器...")
    print("=" * 60)
    print("📱 Web界面地址: http://127.0.0.1:5000")
    print("🔧 现在前端将真正调用main.py进行文件整理")
    print("📖 使用说明:")
    print("   1. 在浏览器中打开 http://127.0.0.1:5000")
    print("   2. 选择AI对话模式或AI工具调用模式")
    print("   3. 输入文件路径和整理需求")
    print("   4. 系统将调用main.py执行真正的文件整理")
    print("=" * 60)
    print("按 Ctrl+C 停止服务器")
    print()
    
    try:
        # 启动集成的Flask应用
        from integrated_app import run_server
        run_server(host='127.0.0.1', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")
        return False

def main():
    """主函数"""
    print("🤖 AI智能文件整理系统 - 集成Web界面")
    print("=" * 60)
    
    # 检查当前目录
    if not Path("integrated_app.py").exists():
        print("❌ 请在web_interface目录中运行此脚本")
        return
    
    # 检查main.py
    if not check_main_py():
        return
    
    # 测试main.py
    if not test_main_py():
        print("⚠️  main.py可能有问题，但继续启动Web服务器")
    
    # 启动服务器
    start_integrated_server()

if __name__ == "__main__":
    main()
