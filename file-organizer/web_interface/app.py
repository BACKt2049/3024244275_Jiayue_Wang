#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI智能文件整理系统 - Web后端API
基于Flask的Web API服务器，集成现有的AI文件整理功能
"""

import os
import sys
import json
import asyncio
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import aiohttp

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 导入现有的AI文件整理模块
try:
    from ai_tool_caller import AIToolCaller, run_ai_file_organization
    from file_organizer_agent import FileOrganizerAgent
    from llm_client import MoonshotLLMClient
    import toml
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保在项目根目录运行此脚本")
    sys.exit(1)

# 配置加载函数
def load_config():
    """加载配置文件"""
    config_path = project_root / "config.toml"
    if config_path.exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            return toml.load(f)
    else:
        # 返回默认配置
        return {
            'llm': {
                'model': 'kimi-k2-0905-preview',
                'base_url': 'https://api.moonshot.cn/v1',
                'api_key': 'your-api-key-here',
                'max_tokens': 4096,
                'temperature': 0.1
            }
        }

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 启用跨域支持

# 全局配置
config = load_config()
ai_tool_caller = None
file_organizer_agent = None
llm_client = None

def initialize_components():
    """初始化AI组件"""
    global ai_tool_caller, file_organizer_agent, llm_client

    try:
        # 创建LLM配置对象
        from llm_client import LLMConfig
        llm_config = LLMConfig(
            model=config['llm']['model'],
            base_url=config['llm']['base_url'],
            api_key=config['llm']['api_key'],
            max_tokens=config['llm'].get('max_tokens', 4096),
            temperature=config['llm'].get('temperature', 0.1)
        )

        # 初始化LLM客户端
        llm_client = MoonshotLLMClient(llm_config)

        # 初始化AI工具调用器
        ai_tool_caller = AIToolCaller(llm_client)

        # 初始化传统文件整理代理
        file_organizer_agent = FileOrganizerAgent()

        logger.info("AI组件初始化成功")
        return True

    except Exception as e:
        logger.error(f"初始化AI组件失败: {e}")
        return False

# 应用启动时初始化组件
if not initialize_components():
    logger.error("无法启动应用，AI组件初始化失败")
    sys.exit(1)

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
        'components': {
            'ai_tool_caller': ai_tool_caller is not None,
            'file_organizer_agent': file_organizer_agent is not None,
            'llm_client': llm_client is not None
        }
    })

@app.route('/api/ai-chat', methods=['POST'])
async def ai_chat():
    """AI对话API"""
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

        # 使用异步上下文管理器处理对话
        async with llm_client as client:
            response = await client.chat_completion([
                {"role": "system", "content": "你是一个专业的文件整理助手。请根据用户的需求，提供文件整理建议和指导。"},
                {"role": "user", "content": message}
            ])

        # 检查是否需要启动文件整理
        if any(keyword in message.lower() for keyword in ['整理', '处理', '分析', 'organize', 'organize']):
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
async def ai_tools():
    """AI工具调用API"""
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

        # 执行AI工具调用
        start_time = datetime.now()

        # 使用异步上下文管理器执行AI工具调用
        async with llm_client as client:
            result = await ai_tool_caller.run_ai_workflow(
                target_path=target_path,
                user_input=task_description,
                create_backup=create_backup,
                dry_run=dry_run
            )

        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()

        # 解析结果
        if result.get('success', False):
            return jsonify({
                'success': True,
                'message': '文件整理完成',
                'stats': result.get('stats', {}),
                'report': result.get('report', ''),
                'processing_time': f"{processing_time:.2f}秒",
                'data': result
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', '未知错误'),
                'data': result
            }), 500

    except Exception as e:
        logger.error(f"AI工具调用失败: {e}")
        return jsonify({
            'success': False,
            'error': f'处理请求时出现错误: {str(e)}'
        }), 500

@app.route('/api/analyze', methods=['POST'])
async def analyze_directory():
    """目录分析API"""
    try:
        data = request.get_json()
        target_path = data.get('target_path', '').strip()

        if not target_path or not Path(target_path).exists():
            return jsonify({
                'success': False,
                'error': '无效的目标路径'
            }), 400

        logger.info(f"开始分析目录: {target_path}")

        # 使用文件分析工具
        from tools.file_analyzer import FileAnalyzer
        analyzer = FileAnalyzer()

        analysis_result = await analyzer.analyze(target_path)

        return jsonify({
            'success': True,
            'data': analysis_result,
            'message': '目录分析完成'
        })

    except Exception as e:
        logger.error(f"目录分析失败: {e}")
        return jsonify({
            'success': False,
            'error': f'分析失败: {str(e)}'
        }), 500

@app.route('/api/classify', methods=['POST'])
async def classify_files():
    """文件分类API"""
    try:
        data = request.get_json()
        target_path = data.get('target_path', '').strip()
        strategy = data.get('strategy', 'smart')
        analysis_result = data.get('analysis_result', {})

        if not target_path or not Path(target_path).exists():
            return jsonify({
                'success': False,
                'error': '无效的目标路径'
            }), 400

        logger.info(f"开始文件分类: {target_path} - {strategy}")

        # 使用文件分类工具
        from tools.file_classifier import FileClassifier
        classifier = FileClassifier()

        classification_result = await classifier.classify_files(
            analysis_result=analysis_result,
            strategy=strategy,
            target_path=target_path
        )

        return jsonify({
            'success': True,
            'data': classification_result,
            'message': '文件分类完成'
        })

    except Exception as e:
        logger.error(f"文件分类失败: {e}")
        return jsonify({
            'success': False,
            'error': f'分类失败: {str(e)}'
        }), 500

@app.route('/api/move', methods=['POST'])
async def move_files():
    """文件移动API"""
    try:
        data = request.get_json()
        target_path = data.get('target_path', '').strip()
        plan = data.get('plan', {})
        create_backup = data.get('create_backup', True)
        dry_run = data.get('dry_run', False)

        if not target_path or not Path(target_path).exists():
            return jsonify({
                'success': False,
                'error': '无效的目标路径'
            }), 400

        logger.info(f"开始文件移动: {target_path}")

        # 使用文件移动工具
        from tools.file_mover import FileMover
        mover = FileMover()

        move_result = await mover.execute_plan(
            plan=plan,
            backup=create_backup,
            target_path=target_path
        )

        return jsonify({
            'success': True,
            'data': move_result,
            'message': '文件移动完成'
        })

    except Exception as e:
        logger.error(f"文件移动失败: {e}")
        return jsonify({
            'success': False,
            'error': f'移动失败: {str(e)}'
        }), 500

@app.route('/api/report', methods=['POST'])
async def generate_report():
    """生成报告API"""
    try:
        data = request.get_json()
        target_path = data.get('target_path', '').strip()
        analysis_result = data.get('analysis_result', {})
        organization_result = data.get('organization_result', {})

        if not target_path:
            return jsonify({
                'success': False,
                'error': '目标路径不能为空'
            }), 400

        logger.info(f"生成报告: {target_path}")

        # 使用文件统计工具
        from tools.file_statistics import FileStatistics
        statistics = FileStatistics()

        report = await statistics.generate_report(
            analysis_result=analysis_result,
            organization_result=organization_result,
            target_path=target_path
        )

        return jsonify({
            'success': True,
            'data': {'report': report},
            'message': '报告生成完成'
        })

    except Exception as e:
        logger.error(f"报告生成失败: {e}")
        return jsonify({
            'success': False,
            'error': f'报告生成失败: {str(e)}'
        }), 500

@app.route('/api/config', methods=['GET'])
def get_config():
    """获取配置信息API"""
    try:
        return jsonify({
            'success': True,
            'data': {
                'llm': {
                    'model': config['llm']['model'],
                    'base_url': config['llm']['base_url']
                },
                'features': {
                    'ai_chat': True,
                    'ai_tools': True,
                    'backup': True,
                    'dry_run': True
                }
            }
        })
    except Exception as e:
        logger.error(f"获取配置失败: {e}")
        return jsonify({
            'success': False,
            'error': f'获取配置失败: {str(e)}'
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
    logger.info(f"启动Web服务器: http://{host}:{port}")
    logger.info("AI智能文件整理系统Web界面已启动")

    app.run(
        host=host,
        port=port,
        debug=debug,
        threaded=True
    )

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='AI智能文件整理系统Web服务器')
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
