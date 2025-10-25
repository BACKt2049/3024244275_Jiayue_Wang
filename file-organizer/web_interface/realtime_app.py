#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实时反馈的Web应用 - 支持WebSocket实时通信
"""

import os
import sys
import subprocess
import json
import logging
import threading
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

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
        'message': '实时Web应用运行正常',
        'main_py': str(project_root / "main.py"),
        'main_py_exists': (project_root / "main.py").exists()
    })

@app.route('/api/run-main', methods=['POST'])
def run_main():
    """运行main.py并实时反馈"""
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
            return jsonify({
                'success': False,
                'error': '目标路径不能为空'
            }), 400

        if not Path(target_path).exists():
            logger.error(f"目标路径不存在: {target_path}")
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

        # 在后台线程中执行main.py
        def run_main_thread():
            try:
                start_time = datetime.now()

                # 使用Popen进行实时输出
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    cwd=str(project_root),
                    bufsize=1,
                    universal_newlines=True
                )

                # 实时读取输出
                while True:
                    output = process.stdout.readline()
                    if output == '' and process.poll() is not None:
                        break
                    if output:
                        # 发送实时输出到前端
                        socketio.emit('main_output', {
                            'type': 'stdout',
                            'content': output.strip(),
                            'timestamp': datetime.now().isoformat()
                        })
                        logger.info(f"输出: {output.strip()}")

                # 读取错误输出
                stderr_output = process.stderr.read()
                if stderr_output:
                    socketio.emit('main_output', {
                        'type': 'stderr',
                        'content': stderr_output.strip(),
                        'timestamp': datetime.now().isoformat()
                    })

                end_time = datetime.now()
                processing_time = (end_time - start_time).total_seconds()

                # 发送完成信号
                socketio.emit('main_complete', {
                    'success': process.returncode == 0,
                    'returncode': process.returncode,
                    'processing_time': f"{processing_time:.2f}秒",
                    'timestamp': datetime.now().isoformat()
                })

            except Exception as e:
                logger.error(f"执行main.py失败: {e}")
                socketio.emit('main_error', {
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })

        # 启动后台线程
        thread = threading.Thread(target=run_main_thread)
        thread.daemon = True
        thread.start()

        return jsonify({
            'success': True,
            'message': 'main.py已启动，正在实时执行...'
        })

    except Exception as e:
        logger.error(f"运行main.py失败: {e}")
        return jsonify({
            'success': False,
            'error': f'执行失败: {str(e)}'
        }), 500

@socketio.on('connect')
def handle_connect():
    """WebSocket连接处理"""
    logger.info('客户端已连接')
    emit('status', {'message': '连接成功'})

@socketio.on('disconnect')
def handle_disconnect():
    """WebSocket断开处理"""
    logger.info('客户端已断开')

def run_server(host='127.0.0.1', port=5000, debug=False):
    """运行服务器"""
    logger.info(f"启动实时Web服务器: http://{host}:{port}")
    logger.info("支持WebSocket实时通信")

    socketio.run(app, host=host, port=port, debug=debug)

if __name__ == '__main__':
    run_server()
