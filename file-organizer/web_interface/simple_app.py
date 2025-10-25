#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的Web应用 - 直接调用main.py
"""

import os
import sys
import subprocess
import json
import logging
from pathlib import Path
from datetime import datetime

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)
CORS(app)

# 项目根目录
project_root = Path(__file__).parent.parent

@app.route('/')
def index():
    """主页"""
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    """静态文件"""
    return send_from_directory('.', filename)

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'message': '简单Web应用运行正常',
        'main_py': str(project_root / "main.py"),
        'main_py_exists': (project_root / "main.py").exists()
    })

@app.route('/api/run-main', methods=['POST'])
def run_main():
    """直接运行main.py"""
    try:
        data = request.get_json()
        logger.info(f"收到请求: {data}")

        target_path = data.get('target_path', '').strip()
        strategy = data.get('strategy', 'ai_tools')
        prompt = data.get('prompt', '')
        backup = data.get('backup', True)
        dry_run = data.get('dry_run', False)

        logger.info(f"目标路径: {target_path}")
        logger.info(f"策略: {strategy}")
        logger.info(f"提示: {prompt}")

        if not target_path:
            logger.error("目标路径为空")
            return jsonify({
                'success': False,
                'error': '目标路径不能为空'
            }), 400

        if not Path(target_path).exists():
            logger.error(f"目标路径不存在: {target_path}")

            # 尝试修复路径
            fixed_path = target_path
            if '\\Users\\Desktop\\' in target_path and '\\Users\\Lenovo\\' not in target_path:
                fixed_path = target_path.replace('\\Users\\Desktop\\', '\\Users\\Lenovo\\Desktop\\')
                logger.info(f"尝试修复路径: {fixed_path}")

                if Path(fixed_path).exists():
                    target_path = fixed_path
                    logger.info(f"路径修复成功: {target_path}")
                else:
                    return jsonify({
                        'success': False,
                        'error': f'目标路径不存在: {target_path}。尝试修复后仍不存在: {fixed_path}'
                    }), 400
            else:
                return jsonify({
                    'success': False,
                    'error': f'目标路径不存在: {target_path}'
                }), 400

        logger.info(f"运行main.py: {target_path}")

        # 构建命令
        cmd = [sys.executable, str(project_root / "main.py")]

        if target_path:
            cmd.extend(["--target", target_path])
        if strategy:
            cmd.extend(["--strategy", strategy])
        if prompt:
            cmd.extend(["--prompt", prompt])
        if backup:
            cmd.append("--backup")
        else:
            cmd.append("--no-backup")
        if dry_run:
            cmd.append("--dry-run")

        logger.info(f"执行命令: {' '.join(cmd)}")

        # 执行main.py - 使用交互式方式
        start_time = datetime.now()

        # 构建输入内容 - 发送完整的任务描述
        user_input = f"智能整理 {target_path}\n"

        logger.info(f"发送输入: {user_input.strip()}")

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

        # 发送用户输入
        stdout, stderr = process.communicate(input=user_input, timeout=300)

        end_time = datetime.now()

        processing_time = (end_time - start_time).total_seconds()

        logger.info(f"main.py执行完成，返回码: {process.returncode}")
        logger.info(f"stdout: {stdout}")
        logger.info(f"stderr: {stderr}")

        if process.returncode == 0:
            return jsonify({
                'success': True,
                'message': 'main.py执行成功',
                'stdout': stdout,
                'stderr': stderr,
                'processing_time': f"{processing_time:.2f}秒"
            })
        else:
            return jsonify({
                'success': False,
                'error': f'main.py执行失败: {stderr}',
                'stdout': stdout,
                'stderr': stderr,
                'returncode': process.returncode
            }), 500

    except subprocess.TimeoutExpired:
        logger.error("执行超时")
        return jsonify({
            'success': False,
            'error': '执行超时（5分钟）'
        }), 500
    except Exception as e:
        logger.error(f"执行main.py失败: {e}")
        return jsonify({
            'success': False,
            'error': f'执行失败: {str(e)}'
        }), 500

def run_server(host='127.0.0.1', port=5000, debug=False):
    """运行服务器"""
    logger.info(f"启动简单Web服务器: http://{host}:{port}")
    logger.info("直接调用main.py进行文件整理")

    app.run(host=host, port=port, debug=debug, threaded=True)

if __name__ == '__main__':
    run_server()
