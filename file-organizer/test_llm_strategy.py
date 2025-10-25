#!/usr/bin/env python3
"""
测试智能策略选择功能
"""

from llm_strategy_selector import get_smart_strategy, explain_strategy


def test_strategy_selection():
    """测试策略选择功能"""
    
    # 测试用例
    test_cases = [
        "请帮我整理下载文件夹，里面有很多文档和图片",
        "我想按时间整理我的照片",
        "我的硬盘空间不够了，需要整理大文件",
        "请帮我整理工作文档，按项目分类",
        "整理我的代码项目文件",
        "按文件类型整理我的文件",
        "智能整理我的文件",
        "整理我的音乐和视频文件",
        "按用途整理文件",
        "整理我的PDF文档"
    ]
    
    print("🤖 智能策略选择测试")
    print("=" * 60)
    
    for i, test_input in enumerate(test_cases, 1):
        print(f"\n📝 测试用例 {i}: {test_input}")
        print("-" * 40)
        
        # 获取策略推荐
        recommendation = get_smart_strategy(test_input)
        
        print(f"✅ 推荐策略: {recommendation['recommended_strategy']}")
        print(f"📊 置信度: {recommendation['confidence']:.2f}")
        print(f"💡 推荐理由: {recommendation['reasoning']}")
        
        # 显示备选策略
        if recommendation['alternative_strategies']:
            print("🔄 备选策略:")
            for alt in recommendation['alternative_strategies']:
                print(f"   • {alt['name']} (置信度: {alt['confidence']:.2f})")
        
        # 显示策略详情
        print(f"\n📋 策略详情:")
        strategy_explanation = explain_strategy(recommendation['recommended_strategy'])
        print(strategy_explanation)
        
        print("\n" + "=" * 60)


def interactive_test():
    """交互式测试"""
    print("🤖 智能策略选择 - 交互式测试")
    print("=" * 50)
    print("输入您的整理需求，系统将智能推荐最佳策略")
    print("输入 'quit' 退出测试")
    print("=" * 50)
    
    while True:
        user_input = input("\n请输入您的整理需求: ").strip()
        
        if user_input.lower() in ['quit', 'exit', '退出']:
            print("👋 测试结束，感谢使用！")
            break
        
        if not user_input:
            print("❌ 请输入有效的需求描述")
            continue
        
        print("\n🤖 正在分析您的需求...")
        recommendation = get_smart_strategy(user_input)
        
        print(f"\n✅ 推荐策略: {recommendation['recommended_strategy']}")
        print(f"📊 置信度: {recommendation['confidence']:.2f}")
        print(f"💡 推荐理由: {recommendation['reasoning']}")
        
        # 显示备选策略
        if recommendation['alternative_strategies']:
            print("\n🔄 备选策略:")
            for alt in recommendation['alternative_strategies']:
                print(f"   • {alt['name']} (置信度: {alt['confidence']:.2f})")
        
        # 询问是否查看策略详情
        show_details = input("\n是否查看策略详情? (y/n): ").strip().lower()
        if show_details == 'y':
            strategy_explanation = explain_strategy(recommendation['recommended_strategy'])
            print(f"\n📋 策略详情:\n{strategy_explanation}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        interactive_test()
    else:
        test_strategy_selection()

