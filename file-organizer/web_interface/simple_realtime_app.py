#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的实时Web应用 - 不使用WebSocket，使用轮询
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

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)

# 项目根目录
project_root = Path(__file__).parent.parent

# 全局状态存储
execution_status = {
    'running': False,
    'output': [],
    'completed': False,
    'success': False,
    'error': None
}

def extract_stats_from_output(output):
    """从main.py输出中提取统计信息"""
    stats = {
        'folders_created': 0,
        'files_moved': 0,
        'files_deleted': 0,
        'total_files': 0
    }

    try:
        # 解析输出中的统计信息
        lines = output.split('\n')
        for line in lines:
            if '创建文件夹' in line or 'folders created' in line.lower():
                # 提取数字
                import re
                numbers = re.findall(r'\d+', line)
                if numbers:
                    stats['folders_created'] = int(numbers[0])
            elif '移动文件' in line or 'files moved' in line.lower():
                numbers = re.findall(r'\d+', line)
                if numbers:
                    stats['files_moved'] = int(numbers[0])
            elif '删除文件' in line or 'files deleted' in line.lower():
                numbers = re.findall(r'\d+', line)
                if numbers:
                    stats['files_deleted'] = int(numbers[0])
            elif '总文件数' in line or 'total files' in line.lower():
                numbers = re.findall(r'\d+', line)
                if numbers:
                    stats['total_files'] = int(numbers[0])
    except Exception as e:
        logger.warning(f"解析统计信息失败: {e}")

    return stats

@app.route('/')
def index():
    """主页 - 重定向到实时页面"""
    return send_from_directory('.', 'simple_realtime.html')

@app.route('/simple_realtime.html')
def realtime_page():
    """实时页面"""
    return send_from_directory('.', 'simple_realtime.html')

@app.route('/<path:filename>')
def static_files(filename):
    """静态文件"""
    return send_from_directory('.', filename)

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'message': '简化实时Web应用运行正常',
        'main_py': str(project_root / "main.py"),
        'main_py_exists': (project_root / "main.py").exists()
    })

@app.route('/api/run-main', methods=['POST'])
def run_main():
    """运行main.py并等待完成"""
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

        # 构建命令 - 只启动main.py，不传参数
        cmd = [sys.executable, str(project_root / "main.py")]

        logger.info(f"执行命令: {' '.join(cmd)}")

        # 构建输入内容 - 确保包含完整的任务描述
        user_input = f"智能整理 {target_path}\n"

        logger.info(f"发送输入: {user_input.strip()}")

        # 直接执行main.py并等待完成
        start_time = datetime.now()

        try:
            # 使用Popen进行交互式通信
            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=str(project_root),
                bufsize=1,
                universal_newlines=True
            )

            # 发送用户输入
            process.stdin.write(user_input)
            process.stdin.flush()
            process.stdin.close()

            # 实时读取输出
            stdout_lines = []
            stderr_lines = []

            # 读取stdout
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    stdout_lines.append(output.strip())
                    logger.info(f"输出: {output.strip()}")

            # 读取stderr
            stderr_output = process.stderr.read()
            if stderr_output:
                stderr_lines = stderr_output.strip().split('\n')
                for line in stderr_lines:
                    if line.strip():
                        logger.info(f"错误: {line.strip()}")

            # 等待进程完成
            process.wait()

            result = type('Result', (), {
                'returncode': process.returncode,
                'stdout': '\n'.join(stdout_lines),
                'stderr': '\n'.join(stderr_lines)
            })()

            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()

            logger.info(f"main.py执行完成，返回码: {result.returncode}")
            logger.info(f"stdout: {result.stdout}")
            logger.info(f"stderr: {result.stderr}")

            # 解析输出，提取统计信息
            stats = extract_stats_from_output(result.stdout)

            if result.returncode == 0:
                return jsonify({
                    'success': True,
                    'message': '文件整理完成',
                    'stdout': result.stdout,
                    'stderr': result.stderr,
                    'stats': stats,
                    'processing_time': f"{processing_time:.2f}秒",
                    'returncode': result.returncode
                })
            else:
                return jsonify({
                    'success': False,
                    'error': f'main.py执行失败: {result.stderr}',
                    'stdout': result.stdout,
                    'stderr': result.stderr,
                    'returncode': result.returncode
                }), 500

        except subprocess.TimeoutExpired:
            logger.error("执行超时")
            return jsonify({
                'success': False,
                'error': "main.py执行超时（5分钟）"
            }), 500
        except Exception as e:
            logger.error(f"执行main.py失败: {e}")
            return jsonify({
                'success': False,
                'error': f'执行失败: {str(e)}'
            }), 500

    except Exception as e:
        logger.error(f"运行main.py失败: {e}")
        return jsonify({
            'success': False,
            'error': f'执行失败: {str(e)}'
        }), 500

@app.route('/api/status/<task_id>', methods=['GET'])
def get_status(task_id):
    """获取执行状态"""
    return jsonify({
        'success': True,
        'status': execution_status
    })

def run_server(host='127.0.0.1', port=5000, debug=False):
    """运行服务器"""
    logger.info(f"启动简化实时Web服务器: http://{host}:{port}")
    logger.info("支持轮询方式获取实时状态")

    app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    run_server()
