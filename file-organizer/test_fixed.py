#!/usr/bin/env python3
"""
修复后的测试脚本
"""

import sys
from pathlib import Path

def test_agent_fixed():
    """修复后的代理测试"""
    print("🔍 测试FileOrganizerAgent（修复版）...")

    try:
        # 添加路径
        sys.path.insert(0, str(Path(__file__).parent.parent / "openmanus"))
        sys.path.insert(0, str(Path(__file__).parent))

        # 导入代理
        from file_organizer_agent import FileOrganizerAgent
        print("✅ FileOrganizerAgent导入成功")

        # 检查类信息
        print(f"  类名: {FileOrganizerAgent.__name__}")
        print(f"  基类: {FileOrganizerAgent.__bases__[0].__name__}")

        # 检查字段信息
        print(f"  字段数量: {len(FileOrganizerAgent.model_fields)}")
        print(f"  字段列表: {list(FileOrganizerAgent.model_fields.keys())}")

        # 检查关键字段
        key_fields = ['name', 'description', 'system_prompt', 'next_step_prompt']
        for field_name in key_fields:
            field = FileOrganizerAgent.model_fields.get(field_name)
            if field:
                value = field.default
                print(f"  {field_name}: {str(value)[:50]}{'...' if len(str(value)) > 50 else ''}")
            else:
                print(f"  {field_name}: 未找到")

        # 检查工具集合
        try:
            tools = FileOrganizerAgent.available_tools
            print(f"  工具集合类型: {type(tools)}")
            if hasattr(tools, 'tool_map'):
                print(f"  工具数量: {len(tools.tool_map)}")
                print(f"  工具列表: {list(tools.tool_map.keys())}")
        except Exception as e:
            print(f"  ❌ 工具集合检查失败: {e}")

        return True

    except Exception as e:
        print(f"❌ 代理测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🧪 FileOrganizerAgent 修复测试")
    print("=" * 50)

    success = test_agent_fixed()

    if success:
        print("\n✅ 测试通过")
        print("💡 现在可以尝试运行: python main.py --target your_directory --dry-run")
    else:
        print("\n❌ 测试失败")
        print("💡 请检查错误信息并修复问题")

if __name__ == "__main__":
    main()
