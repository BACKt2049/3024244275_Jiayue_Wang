#!/usr/bin/env python3
"""
修复Pydantic v2类型注解问题
"""

import os
import re
from pathlib import Path

def fix_pydantic_annotations(file_path):
    """修复单个文件的Pydantic注解问题"""
    print(f"🔧 修复文件: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content

    # 1. 添加ClassVar导入
    if 'from typing import' in content and 'ClassVar' not in content:
        content = re.sub(
            r'from typing import ([^\\n]+)',
            r'from typing import \1, ClassVar',
            content
        )

    # 2. 修复类属性注解
    # 查找所有类属性定义
    class_attr_pattern = r'(\s+)([A-Z_][A-Z0-9_]*)\s*=\s*\{'

    def replace_attr(match):
        indent = match.group(1)
        attr_name = match.group(2)
        return f'{indent}{attr_name}: ClassVar[dict] = {{'

    content = re.sub(class_attr_pattern, replace_attr, content)

    # 3. 修复集合类型
    class_set_pattern = r'(\s+)([A-Z_][A-Z0-9_]*)\s*=\s*\{[^}]*\}'

    def replace_set(match):
        indent = match.group(1)
        attr_name = match.group(2)
        return f'{indent}{attr_name}: ClassVar[set] = {{'

    content = re.sub(class_set_pattern, replace_set, content)

    # 4. 修复列表类型
    class_list_pattern = r'(\s+)([A-Z_][A-Z0-9_]*)\s*=\s*\['

    def replace_list(match):
        indent = match.group(1)
        attr_name = match.group(2)
        return f'{indent}{attr_name}: ClassVar[list] = ['

    content = re.sub(class_list_pattern, replace_list, content)

    # 如果内容有变化，写回文件
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ 修复完成: {file_path}")
        return True
    else:
        print(f"ℹ️ 无需修复: {file_path}")
        return False

def main():
    """主函数"""
    print("🔧 修复Pydantic v2类型注解问题")
    print("=" * 50)

    tools_dir = Path("tools")
    if not tools_dir.exists():
        print("❌ tools目录不存在")
        return

    fixed_files = []

    # 遍历所有Python文件
    for py_file in tools_dir.glob("*.py"):
        if py_file.name == "__init__.py":
            continue

        if fix_pydantic_annotations(py_file):
            fixed_files.append(py_file.name)

    print(f"\n📊 修复结果:")
    print(f"  修复文件数: {len(fixed_files)}")
    if fixed_files:
        print(f"  修复的文件: {', '.join(fixed_files)}")
    else:
        print("  无需修复的文件")

    print("\n✅ 修复完成！")
    print("💡 现在可以尝试运行: python main.py --target your_directory --dry-run")

if __name__ == "__main__":
    main()
