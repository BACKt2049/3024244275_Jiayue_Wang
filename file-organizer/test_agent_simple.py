#!/usr/bin/env python3
"""
简化代理测试脚本
"""

import sys
from pathlib import Path

def test_agent_simple():
    """简化代理测试"""
    print("🔍 测试FileOrganizerAgent...")

    try:
        # 添加路径
        sys.path.insert(0, str(Path(__file__).parent.parent / "openmanus"))
        sys.path.insert(0, str(Path(__file__).parent))

        # 导入代理
        from file_organizer_agent import FileOrganizerAgent
        print("✅ FileOrganizerAgent导入成功")

        # 检查基本属性（通过类字段访问）
        print(f"  代理名称: {FileOrganizerAgent.model_fields.get('name', 'N/A')}")
        print(f"  代理描述: {FileOrganizerAgent.model_fields.get('description', 'N/A')}")

        # 检查提示词
        system_prompt = FileOrganizerAgent.model_fields.get('system_prompt', '')
        next_step_prompt = FileOrganizerAgent.model_fields.get('next_step_prompt', '')
        print(f"  系统提示词长度: {len(system_prompt) if system_prompt else 0}")
        print(f"  下一步提示词长度: {len(next_step_prompt) if next_step_prompt else 0}")

        # 检查工具集合
        print(f"  可用工具数量: {len(FileOrganizerAgent.available_tools.tool_map)}")

        return True

    except Exception as e:
        print(f"❌ 代理测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🧪 FileOrganizerAgent 简化测试")
    print("=" * 50)

    success = test_agent_simple()

    if success:
        print("\n✅ 测试通过")
    else:
        print("\n❌ 测试失败")

if __name__ == "__main__":
    main()
