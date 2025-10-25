#!/usr/bin/env python3
"""
简化API测试脚本 - 快速测试file-organizer功能
"""

import os
import sys
from pathlib import Path

def test_environment():
    """测试环境"""
    print("🔍 测试环境...")

    try:
        # 检查Python版本
        python_version = sys.version_info
        print(f"✅ Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")

        if python_version < (3, 8):
            print("⚠️ 建议使用Python 3.8或更高版本")

        # 检查当前目录
        current_dir = Path.cwd()
        print(f"✅ 当前目录: {current_dir}")

        # 检查file-organizer目录
        if current_dir.name == "file-organizer":
            print("✅ 在file-organizer目录中")
        else:
            print("⚠️ 不在file-organizer目录中")

        return True

    except Exception as e:
        print(f"❌ 环境测试失败: {e}")
        return False

def test_basic_imports():
    """测试基本导入"""
    print("\n🔍 测试基本导入...")

    try:
        # 测试基本模块
        import argparse
        import asyncio
        from pathlib import Path
        from collections import defaultdict
        from datetime import datetime
        print("✅ 基本模块导入成功")

        # 测试OpenManus路径
        sys.path.insert(0, str(Path(__file__).parent.parent / "openmanus"))
        print("✅ OpenManus路径添加成功")

        return True

    except Exception as e:
        print(f"❌ 基本导入失败: {e}")
        return False

def test_openmanus_core():
    """测试OpenManus核心模块"""
    print("\n🔍 测试OpenManus核心模块...")

    try:
        # 测试核心模块
        from app.logger import logger
        print("✅ OpenManus logger导入成功")

        from app.tool.base import BaseTool, ToolResult
        print("✅ OpenManus BaseTool导入成功")

        from app.agent.toolcall import ToolCallAgent
        print("✅ OpenManus ToolCallAgent导入成功")

        from app.tool import Terminate, ToolCollection
        print("✅ OpenManus 工具模块导入成功")

        return True

    except Exception as e:
        print(f"❌ OpenManus核心模块导入失败: {e}")
        return False

def test_file_organizer_tools():
    """测试file-organizer工具"""
    print("\n🔍 测试file-organizer工具...")

    try:
        # 添加当前目录到路径
        sys.path.insert(0, str(Path(__file__).parent))

        # 测试工具导入
        from tools.file_analyzer import FileAnalyzer
        print("✅ FileAnalyzer导入成功")

        from tools.file_classifier import FileClassifier
        print("✅ FileClassifier导入成功")

        from tools.file_mover import FileMover
        print("✅ FileMover导入成功")

        from tools.duplicate_detector import DuplicateDetector
        print("✅ DuplicateDetector导入成功")

        from tools.file_statistics import FileStatistics
        print("✅ FileStatistics导入成功")

        from tools.file_cleaner import FileCleaner
        print("✅ FileCleaner导入成功")

        return True

    except Exception as e:
        print(f"❌ file-organizer工具导入失败: {e}")
        return False

def test_tool_instantiation():
    """测试工具实例化"""
    print("\n🔍 测试工具实例化...")

    try:
        from tools.file_analyzer import FileAnalyzer
        from tools.file_classifier import FileClassifier
        from tools.file_mover import FileMover

        # 创建工具实例
        analyzer = FileAnalyzer()
        classifier = FileClassifier()
        mover = FileMover()

        print("✅ 工具实例化成功")
        print(f"  - FileAnalyzer: {analyzer.name}")
        print(f"  - FileClassifier: {classifier.name}")
        print(f"  - FileMover: {mover.name}")

        return True

    except Exception as e:
        print(f"❌ 工具实例化失败: {e}")
        return False

def test_agent_import():
    """测试代理导入"""
    print("\n🔍 测试代理导入...")

    try:
        from file_organizer_agent import FileOrganizerAgent
        print("✅ FileOrganizerAgent导入成功")

        # 检查代理属性（通过model_fields访问）
        name_field = FileOrganizerAgent.model_fields.get('name')
        description_field = FileOrganizerAgent.model_fields.get('description')
        system_prompt_field = FileOrganizerAgent.model_fields.get('system_prompt')
        next_step_prompt_field = FileOrganizerAgent.model_fields.get('next_step_prompt')

        print(f"  代理名称: {name_field.default if name_field else 'N/A'}")
        print(f"  代理描述: {description_field.default if description_field else 'N/A'}")

        # 测试代理类方法
        system_prompt = system_prompt_field.default if system_prompt_field else ""
        next_step_prompt = next_step_prompt_field.default if next_step_prompt_field else ""
        print(f"  系统提示词长度: {len(system_prompt)}")
        print(f"  下一步提示词长度: {len(next_step_prompt)}")

        return True

    except Exception as e:
        print(f"❌ 代理导入失败: {e}")
        return False

def test_configuration():
    """测试配置"""
    print("\n🔍 测试配置...")

    try:
        config_file = Path("config.toml")
        if config_file.exists():
            print("✅ 配置文件存在")

            # 读取配置
            import tomli
            with open(config_file, 'rb') as f:
                config = tomli.load(f)

            print(f"  配置键: {list(config.keys())}")

            # 检查file_organizer配置
            if 'file_organizer' in config:
                print("✅ file_organizer配置存在")
                org_config = config['file_organizer']
                print(f"  默认策略: {org_config.get('default_strategy', 'N/A')}")
                print(f"  最大步骤: {org_config.get('max_steps', 'N/A')}")
                print(f"  预览模式: {org_config.get('dry_run', 'N/A')}")

            return True
        else:
            print("⚠️ 配置文件不存在")
            return False

    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        return False

def test_main_script():
    """测试主脚本"""
    print("\n🔍 测试主脚本...")

    try:
        main_file = Path("main.py")
        if main_file.exists():
            print("✅ 主脚本存在")

            # 检查主脚本内容
            with open(main_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # 检查关键组件
            if "FileOrganizerAgent" in content:
                print("✅ 主脚本包含FileOrganizerAgent")

            if "argparse" in content:
                print("✅ 主脚本包含参数解析")

            if "asyncio" in content:
                print("✅ 主脚本包含异步支持")

            return True
        else:
            print("❌ 主脚本不存在")
            return False

    except Exception as e:
        print(f"❌ 主脚本测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🧪 File Organizer 简化API测试")
    print("=" * 50)

    # 运行所有测试
    tests = [
        ("环境测试", test_environment),
        ("基本导入", test_basic_imports),
        ("OpenManus核心", test_openmanus_core),
        ("file-organizer工具", test_file_organizer_tools),
        ("工具实例化", test_tool_instantiation),
        ("代理导入", test_agent_import),
        ("配置测试", test_configuration),
        ("主脚本测试", test_main_script)
    ]

    results = []

    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append(result)
            print(f"{'✅' if result else '❌'} {test_name}: {'通过' if result else '失败'}")
        except Exception as e:
            print(f"❌ {test_name}: 异常 - {e}")
            results.append(False)

    # 计算成功率
    passed = sum(results)
    total = len(results)
    success_rate = (passed / total) * 100

    print(f"\n📊 测试结果:")
    print(f"  通过: {passed}/{total}")
    print(f"  成功率: {success_rate:.1f}%")

    if success_rate >= 75:
        print("\n🎉 API测试通过！")
        print("💡 可以运行: python main.py --target your_directory --dry-run")
    elif success_rate >= 50:
        print("\n⚠️ API测试部分通过")
        print("💡 建议检查失败的组件")
    else:
        print("\n❌ API测试失败较多")
        print("💡 建议检查环境配置")

    return success_rate >= 50

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️ 测试被中断")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 测试异常: {e}")
        sys.exit(1)
