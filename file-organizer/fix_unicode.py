#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复main.py中的Unicode字符问题
"""

import re

def fix_unicode_chars():
    """修复Unicode字符"""
    file_path = "main.py"
    
    # 读取文件
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Unicode字符替换映射
    replacements = {
        '🤖': '[AI]',
        '💬': '[对话]',
        '📋': '[任务]',
        '🧠': '[分析]',
        '⏳': '[等待]',
        '✅': '[成功]',
        '⚠️': '[警告]',
        '❌': '[错误]',
        '🔍': '[检查]',
        '🚀': '[启动]',
        '📱': '[界面]',
        '💡': '[提示]',
        '📝': '[示例]',
        '🔧': '[功能]',
        '🛠️': '[工具]'
    }
    
    # 执行替换
    for unicode_char, replacement in replacements.items():
        content = content.replace(unicode_char, replacement)
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("Unicode字符修复完成")

if __name__ == "__main__":
    fix_unicode_chars()
