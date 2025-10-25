#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI智能文件整理系统 - 集成Web API
真正集成main.py的Web接口
"""

import os
import sys
import json
import subprocess
import asyncio
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 启用跨域支持

@app.route('/')
def index():
    """主页路由"""
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    """静态文件路由"""
    return send_from_directory('.', filename)

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查API"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0',
        'message': 'AI智能文件整理系统Web接口正常运行'
    })

@app.route('/api/ai-chat', methods=['POST'])
def ai_chat():
    """AI对话API - 调用main.py的AI功能"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        mode = data.get('mode', 'ai-chat')
        
        if not message:
            return jsonify({
                'success': False,
                'error': '消息内容不能为空'
            }), 400
        
        logger.info(f"收到AI对话请求: {message}")
        
        # 检查是否需要启动文件整理
        if any(keyword in message.lower() for keyword in ['整理', '处理', '分析', 'organize']):
            # 提取路径信息
            import re
            path_patterns = [
                r'([A-Za-z]:[^\s]*)',  # Windows路径
                r'([/][^\s]*)',  # Unix路径
            ]
            
            target_path = None
            for pattern in path_patterns:
                match = re.search(pattern, message)
                if match:
                    target_path = match.group(1)
                    break
            
            if target_path and Path(target_path).exists():
                return jsonify({
                    'success': True,
                    'response': f"我理解您想要整理 {target_path} 目录。让我为您分析并执行整理操作。",
                    'action': 'start_processing',
                    'task': {
                        'target_path': target_path,
                        'description': message
                    }
                })
        
        # 简单的AI回复（可以后续集成真正的LLM）
        response = f"我理解您的需求：{message}。请提供具体的文件路径，我将为您执行智能整理。"
        
        return jsonify({
            'success': True,
            'response': response,
            'action': 'chat'
        })
        
    except Exception as e:
        logger.error(f"AI对话处理失败: {e}")
        return jsonify({
            'success': False,
            'error': f'处理请求时出现错误: {str(e)}'
        }), 500

@app.route('/api/ai-tools', methods=['POST'])
def ai_tools():
    """AI工具调用API - 真正调用main.py"""
    try:
        data = request.get_json()
        target_path = data.get('target_path', '').strip()
        task_description = data.get('task_description', '').strip()
        create_backup = data.get('create_backup', True)
        dry_run = data.get('dry_run', False)
        
        # 验证输入
        if not target_path:
            return jsonify({
                'success': False,
                'error': '目标路径不能为空'
            }), 400
        
        if not task_description:
            return jsonify({
                'success': False,
                'error': '任务描述不能为空'
            }), 400
        
        if not Path(target_path).exists():
            return jsonify({
                'success': False,
                'error': '目标路径不存在'
            }), 400
        
        logger.info(f"收到AI工具调用请求: {target_path} - {task_description}")
        
        # 构建main.py命令
        cmd = [
            sys.executable, 
            str(project_root / "main.py"),
            "--target", target_path,
            "--strategy", "ai_tools",
            "--prompt", task_description
        ]
        
        if create_backup:
            cmd.append("--backup")
        else:
            cmd.append("--no-backup")
            
        if dry_run:
            cmd.append("--dry-run")
        
        logger.info(f"执行命令: {' '.join(cmd)}")
        
        # 执行main.py
        start_time = datetime.now()
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=str(project_root),
                timeout=300  # 5分钟超时
            )
            
            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()
            
            if result.returncode == 0:
                # 解析输出
                output = result.stdout
                error_output = result.stderr
                
                # 尝试从输出中提取统计信息
                stats = extract_stats_from_output(output)
                
                return jsonify({
                    'success': True,
                    'message': '文件整理完成',
                    'stats': stats,
                    'output': output,
                    'processing_time': f"{processing_time:.2f}秒",
                    'data': {
                        'target_path': target_path,
                        'task_description': task_description,
                        'stdout': output,
                        'stderr': error_output
                    }
                })
            else:
                return jsonify({
                    'success': False,
                    'error': f'执行失败: {result.stderr}',
                    'data': {
                        'returncode': result.returncode,
                        'stdout': result.stdout,
                        'stderr': result.stderr
                    }
                }), 500
                
        except subprocess.TimeoutExpired:
            return jsonify({
                'success': False,
                'error': '执行超时（5分钟）'
            }), 500
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'执行过程中出现错误: {str(e)}'
            }), 500
        
    except Exception as e:
        logger.error(f"AI工具调用失败: {e}")
        return jsonify({
            'success': False,
            'error': f'处理请求时出现错误: {str(e)}'
        }), 500

def extract_stats_from_output(output: str) -> Dict[str, Any]:
    """从输出中提取统计信息"""
    stats = {
        'folders_created': 0,
        'files_moved': 0,
        'files_deleted': 0,
        'total_files': 0
    }
    
    try:
        # 简单的统计信息提取
        lines = output.split('\n')
        for line in lines:
            if '创建文件夹' in line or '创建目录' in line:
                # 尝试提取数字
                import re
                numbers = re.findall(r'\d+', line)
                if numbers:
                    stats['folders_created'] = int(numbers[0])
            elif '移动文件' in line or '移动' in line:
                numbers = re.findall(r'\d+', line)
                if numbers:
                    stats['files_moved'] = int(numbers[0])
            elif '删除文件' in line or '删除' in line:
                numbers = re.findall(r'\d+', line)
                if numbers:
                    stats['files_deleted'] = int(numbers[0])
            elif '总文件数' in line or '文件总数' in line:
                numbers = re.findall(r'\d+', line)
                if numbers:
                    stats['total_files'] = int(numbers[0])
    except Exception as e:
        logger.warning(f"提取统计信息失败: {e}")
    
    return stats

@app.route('/api/run-main', methods=['POST'])
def run_main():
    """直接运行main.py的API"""
    try:
        data = request.get_json()
        args = data.get('args', [])
        
        # 构建命令
        cmd = [sys.executable, str(project_root / "main.py")] + args
        
        logger.info(f"执行main.py: {' '.join(cmd)}")
        
        # 执行命令
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(project_root),
            timeout=300
        )
        
        return jsonify({
            'success': result.returncode == 0,
            'returncode': result.returncode,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'command': ' '.join(cmd)
        })
        
    except Exception as e:
        logger.error(f"运行main.py失败: {e}")
        return jsonify({
            'success': False,
            'error': f'运行失败: {str(e)}'
        }), 500

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({
        'success': False,
        'error': '请求的资源不存在'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({
        'success': False,
        'error': '服务器内部错误'
    }), 500

def run_server(host='127.0.0.1', port=5000, debug=False):
    """运行Flask服务器"""
    logger.info(f"启动集成Web服务器: http://{host}:{port}")
    logger.info("AI智能文件整理系统Web界面已启动")
    logger.info("现在真正调用main.py进行文件整理")
    
    app.run(
        host=host,
        port=port,
        debug=debug,
        threaded=True
    )

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='AI智能文件整理系统集成Web服务器')
    parser.add_argument('--host', default='127.0.0.1', help='服务器主机地址')
    parser.add_argument('--port', type=int, default=5000, help='服务器端口')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    
    args = parser.parse_args()
    
    try:
        run_server(host=args.host, port=args.port, debug=args.debug)
    except KeyboardInterrupt:
        logger.info("服务器已停止")
    except Exception as e:
        logger.error(f"服务器启动失败: {e}")
        sys.exit(1)
