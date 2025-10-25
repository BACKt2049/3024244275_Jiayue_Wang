#!/usr/bin/env python3
"""
诊断FileOrganizerAgent问题
"""

import sys
from pathlib import Path

def diagnose_agent():
    """诊断FileOrganizerAgent问题"""
    print("🔍 诊断FileOrganizerAgent...")

    try:
        # 添加路径
        sys.path.insert(0, str(Path(__file__).parent.parent / "openmanus"))
        sys.path.insert(0, str(Path(__file__).parent))

        print("✅ 路径添加成功")

        # 测试导入
        from file_organizer_agent import FileOrganizerAgent
        print("✅ FileOrganizerAgent导入成功")

        # 检查类属性
        print(f"  类名: {FileOrganizerAgent.__name__}")
        print(f"  基类: {FileOrganizerAgent.__bases__}")

        # 检查name属性（通过model_fields访问）
        try:
            name_field = FileOrganizerAgent.model_fields.get('name')
            if name_field:
                name = name_field.default
                print(f"  name属性: {name}")
                print(f"  name类型: {type(name)}")
            else:
                print("  ❌ name字段未找到")
        except Exception as e:
            print(f"  ❌ name属性访问失败: {e}")

        # 检查description属性
        try:
            description_field = FileOrganizerAgent.model_fields.get('description')
            if description_field:
                description = description_field.default
                print(f"  description属性: {description}")
                print(f"  description类型: {type(description)}")
            else:
                print("  ❌ description字段未找到")
        except Exception as e:
            print(f"  ❌ description属性访问失败: {e}")

        # 检查system_prompt属性
        try:
            system_prompt_field = FileOrganizerAgent.model_fields.get('system_prompt')
            if system_prompt_field:
                system_prompt = system_prompt_field.default
                print(f"  system_prompt属性: {system_prompt[:50]}...")
                print(f"  system_prompt类型: {type(system_prompt)}")
            else:
                print("  ❌ system_prompt字段未找到")
        except Exception as e:
            print(f"  ❌ system_prompt属性访问失败: {e}")

        # 检查next_step_prompt属性
        try:
            next_step_prompt_field = FileOrganizerAgent.model_fields.get('next_step_prompt')
            if next_step_prompt_field:
                next_step_prompt = next_step_prompt_field.default
                print(f"  next_step_prompt属性: {next_step_prompt[:50]}...")
                print(f"  next_step_prompt类型: {type(next_step_prompt)}")
            else:
                print("  ❌ next_step_prompt字段未找到")
        except Exception as e:
            print(f"  ❌ next_step_prompt属性访问失败: {e}")

        # 检查类方法
        try:
            methods = [method for method in dir(FileOrganizerAgent) if not method.startswith('_')]
            print(f"  类方法: {methods[:10]}...")
        except Exception as e:
            print(f"  ❌ 类方法检查失败: {e}")

        return True

    except Exception as e:
        print(f"❌ 诊断失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🧪 FileOrganizerAgent 诊断")
    print("=" * 50)

    success = diagnose_agent()

    if success:
        print("\n✅ 诊断完成")
    else:
        print("\n❌ 诊断失败")

if __name__ == "__main__":
    main()
