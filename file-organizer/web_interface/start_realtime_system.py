#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动实时文件整理系统
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def start_system():
    """启动整个系统"""
    print("🚀 启动AI文件整理系统...")

    # 检查依赖
    try:
        import flask
        print("✅ Flask已安装")
    except ImportError:
        print("❌ Flask未安装，正在安装...")
        subprocess.run([sys.executable, "-m", "pip", "install", "flask", "flask-cors"])

    # 启动Web服务器
    print("🌐 启动Web服务器...")

    # 获取当前目录
    current_dir = Path(__file__).parent
    app_file = current_dir / "simple_realtime_app.py"

    if not app_file.exists():
        print(f"❌ 找不到应用文件: {app_file}")
        return

    print(f"📁 应用文件: {app_file}")
    print("🌐 访问地址: http://127.0.0.1:5000")
    print("📱 前端页面: http://127.0.0.1:5000/simple_realtime.html")
    print("⏹️  按 Ctrl+C 停止服务器")
    print("=" * 50)

    try:
        # 启动Flask应用
        subprocess.run([sys.executable, str(app_file)])
    except KeyboardInterrupt:
        print("\n🛑 服务器已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")

if __name__ == '__main__':
    start_system()
