#!/usr/bin/env python3
"""
文件整理系统 - 修复版本
解决导入问题
"""

import argparse
import asyncio
import sys
from pathlib import Path

# 添加OpenManus路径到系统路径
sys.path.insert(0, str(Path(__file__).parent.parent / "openmanus"))

# 添加当前目录到路径，以便导入tools模块
sys.path.insert(0, str(Path(__file__).parent))

try:
    from file_organizer_agent import FileOrganizerAgent
    from app.logger import logger
except ImportError as e:
    print(f"❌ 导入错误: {e}")
    print("💡 请确保在file-organizer目录下运行此脚本")
    sys.exit(1)


async def main():
    """主程序入口"""
    parser = argparse.ArgumentParser(
        description="File Organizer - 智能文件整理系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python run_fixed.py --target "C:\\Users\\Lenovo\\Downloads" --dry-run
  python run_fixed.py --target "C:\\Users\\Lenovo\\Desktop" --strategy by_type --backup
  python run_fixed.py --target "C:\\Users\\Lenovo\\Documents" --strategy smart --prompt "整理文档文件"
        """
    )

    parser.add_argument(
        "--target",
        type=str,
        required=True,
        help="目标目录路径（绝对路径）"
    )

    parser.add_argument(
        "--strategy",
        type=str,
        default="smart",
        choices=["smart", "by_type", "by_date", "by_size", "by_usage"],
        help="整理策略 (默认: smart)"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="预览模式，不实际执行文件操作"
    )

    parser.add_argument(
        "--backup",
        action="store_true",
        help="启用备份功能"
    )

    parser.add_argument(
        "--prompt",
        type=str,
        help="自定义提示信息"
    )

    args = parser.parse_args()

    # 验证目标路径
    target_path = Path(args.target)
    if not target_path.exists():
        print(f"❌ 错误：目录 {target_path} 不存在")
        return

    if not target_path.is_dir():
        print(f"❌ 错误：{target_path} 不是一个目录")
        return

    # 转换为绝对路径
    target_path = target_path.resolve()

    print("🎯 File Organizer - 智能文件整理系统")
    print("=" * 60)
    print(f"📁 目标目录: {target_path}")
    print(f"📋 整理策略: {args.strategy}")
    print(f"👀 预览模式: {args.dry_run}")
    print(f"💾 备份模式: {args.backup}")
    if args.prompt:
        print(f"💬 自定义提示: {args.prompt}")
    print("=" * 60)

    try:
        # 创建代理实例
        logger.info("🚀 初始化文件整理代理...")
        agent = await FileOrganizerAgent.create(
            target_path=target_path,
            strategy=args.strategy,
            dry_run=args.dry_run,
            backup_enabled=args.backup
        )

        # 运行代理
        logger.info("🔄 开始执行文件整理任务...")
        if args.prompt:
            result = await agent.run(args.prompt)
        else:
            result = await agent.run("请执行文件整理任务")

        print("\n✅ 任务完成!")
        print(f"📊 执行结果: {result}")

    except Exception as e:
        logger.error(f"❌ 执行失败: {e}")
        print(f"❌ 错误: {e}")
        return

    finally:
        # 清理资源
        if 'agent' in locals():
            await agent.cleanup()
            logger.info("🧹 资源清理完成")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断操作")
    except Exception as e:
        print(f"❌ 程序异常: {e}")
        sys.exit(1)
