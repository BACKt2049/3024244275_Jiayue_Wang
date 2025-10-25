#!/usr/bin/env python3
"""
快速运行测试脚本
"""

import subprocess
import sys
from pathlib import Path

def run_test(test_script):
    """运行测试脚本"""
    print(f"🚀 运行测试: {test_script}")
    print("-" * 50)

    try:
        result = subprocess.run([sys.executable, test_script],
                              capture_output=True, text=True, cwd=Path(__file__).parent)

        print("STDOUT:")
        print(result.stdout)

        if result.stderr:
            print("STDERR:")
            print(result.stderr)

        print(f"返回码: {result.returncode}")
        return result.returncode == 0

    except Exception as e:
        print(f"❌ 运行测试失败: {e}")
        return False

def main():
    """主函数"""
    print("🧪 File Organizer 快速测试")
    print("=" * 50)

    # 测试脚本列表
    test_scripts = [
        "test_simple_api.py",
        "test_api.py"
    ]

    results = []

    for test_script in test_scripts:
        if Path(test_script).exists():
            print(f"\n📋 运行测试: {test_script}")
            success = run_test(test_script)
            results.append(success)
            print(f"结果: {'✅ 通过' if success else '❌ 失败'}")
        else:
            print(f"⚠️ 测试脚本不存在: {test_script}")
            results.append(False)

    # 总结
    passed = sum(results)
    total = len(results)

    print(f"\n📊 总体结果:")
    print(f"  通过: {passed}/{total}")
    print(f"  成功率: {(passed/total)*100:.1f}%")

    if passed == total:
        print("\n🎉 所有测试通过！")
    elif passed > 0:
        print("\n⚠️ 部分测试通过")
    else:
        print("\n❌ 所有测试失败")

if __name__ == "__main__":
    main()
