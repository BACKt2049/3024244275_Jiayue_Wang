#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI智能文件整理系统 - Web服务器启动脚本
简化启动Web界面的脚本
"""

import os
import sys
import subprocess
from pathlib import Path

def check_dependencies():
    """检查依赖是否安装"""
    try:
        import flask
        import flask_cors
        print("✅ Flask依赖已安装")
        return True
    except ImportError as e:
        print(f"❌ Flask依赖未安装: {e}")
        return False

def install_dependencies():
    """安装依赖"""
    print("正在安装Web界面依赖...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ 依赖安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖安装失败: {e}")
        return False

def start_web_server():
    """启动Web服务器"""
    print("🚀 启动AI智能文件整理系统Web界面...")
    print("=" * 50)
    print("📱 Web界面地址: http://127.0.0.1:5000")
    print("🔧 管理界面: http://127.0.0.1:5000/api/health")
    print("📖 使用说明:")
    print("   1. 在浏览器中打开 http://127.0.0.1:5000")
    print("   2. 选择AI对话模式或AI工具调用模式")
    print("   3. 输入文件路径和整理需求")
    print("   4. 等待AI处理完成")
    print("=" * 50)
    print("按 Ctrl+C 停止服务器")
    print()

    try:
        # 启动Flask应用
        from app import run_server
        run_server(host='127.0.0.1', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")
        return False

def main():
    """主函数"""
    print("🤖 AI智能文件整理系统 - Web界面")
    print("=" * 50)

    # 检查当前目录
    if not Path("app.py").exists():
        print("❌ 请在web_interface目录中运行此脚本")
        return

    # 检查依赖
    if not check_dependencies():
        print("正在安装依赖...")
        if not install_dependencies():
            print("❌ 无法安装依赖，请手动安装:")
            print("   pip install -r requirements.txt")
            return

    # 检查配置文件
    config_file = Path("../config.toml")
    if not config_file.exists():
        print("❌ 未找到配置文件 config.toml")
        print("请确保在项目根目录有正确的配置文件")
        return

    # 启动服务器
    start_web_server()

if __name__ == "__main__":
    main()
