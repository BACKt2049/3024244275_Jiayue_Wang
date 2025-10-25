#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动简单的Web应用 - 直接调用main.py
"""

import os
import sys
import subprocess
from pathlib import Path

def check_environment():
    """检查环境"""
    print("🔍 检查环境...")

    # 检查main.py
    main_py = Path("../main.py")
    if main_py.exists():
        print("✅ main.py存在")
    else:
        print("❌ main.py不存在")
        return False

    # 检查Flask依赖
    try:
        import flask
        import flask_cors
        print("✅ Flask依赖已安装")
    except ImportError as e:
        print(f"❌ Flask依赖未安装: {e}")
        print("请运行: pip install flask flask-cors")
        return False

    return True

def start_simple_server():
    """启动简单服务器"""
    print("🚀 启动简单Web应用...")
    print("=" * 50)
    print("📱 Web界面地址: http://127.0.0.1:5000")
    print("🔧 直接调用main.py进行文件整理")
    print("=" * 50)
    print("按 Ctrl+C 停止服务器")
    print()

    try:
        from simple_app import run_server
        run_server(host='127.0.0.1', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")

def main():
    """主函数"""
    print("🤖 AI智能文件整理系统 - 简单Web应用")
    print("=" * 50)

    # 检查环境
    if not check_environment():
        print("❌ 环境检查失败，无法启动服务器")
        return

    # 启动服务器
    start_simple_server()

if __name__ == "__main__":
    main()
