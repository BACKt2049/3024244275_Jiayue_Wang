#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
在conda环境中启动Web服务器
确保在正确的conda环境中运行
"""

import os
import sys
import subprocess
from pathlib import Path

def check_conda_environment():
    """检查是否在conda环境中"""
    conda_env = os.environ.get('CONDA_DEFAULT_ENV')
    if conda_env:
        print(f"✅ 当前conda环境: {conda_env}")
        return True
    else:
        print("⚠️  未检测到conda环境，但继续运行")
        return False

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

def start_conda_server():
    """启动conda环境中的Web服务器"""
    print("🚀 在conda环境中启动Web服务器...")
    print("=" * 60)
    print("📱 Web界面地址: http://127.0.0.1:5000")
    print("🔧 现在前端将真正调用main.py进行文件整理")
    print("🐍 运行环境: conda")
    print("📖 使用说明:")
    print("   1. 在浏览器中打开 http://127.0.0.1:5000")
    print("   2. 选择AI对话模式或AI工具调用模式")
    print("   3. 输入文件路径和整理需求")
    print("   4. 系统将在conda环境中调用main.py执行文件整理")
    print("=" * 60)
    print("按 Ctrl+C 停止服务器")
    print()

    try:
        # 启动conda环境的Flask应用
        from conda_app import run_server
        run_server(host='127.0.0.1', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")
        return False

def main():
    """主函数"""
    print("🤖 AI智能文件整理系统 - Conda环境Web界面")
    print("=" * 60)

    # 检查当前目录
    if not Path("conda_app.py").exists():
        print("❌ 请在web_interface目录中运行此脚本")
        return

    # 检查conda环境
    check_conda_environment()

    # 检查main.py
    if not check_main_py():
        return

    # 测试main.py
    if not test_main_py():
        print("⚠️  main.py可能有问题，但继续启动Web服务器")

    # 启动服务器
    start_conda_server()

if __name__ == "__main__":
    main()
