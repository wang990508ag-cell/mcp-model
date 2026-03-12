#!/usr/bin/env python3
"""
Vision MCP 直接测试脚本
直接调用服务器中的函数进行测试
"""

import sys
import os
sys.path.insert(0, '/Users/whl/PythonProjects/AI test web/vision_mcp')

from server import click_by_vision
import asyncio

async def main():
    """主函数"""
    print("="*60)
    print("🚀 Vision MCP 直接测试")
    print("="*60)
    print()
    
    print("⚠️  请确保:")
    print("   • Ollama 正在运行 (ollama serve)")
    print("   • qwen3-vl:8b 模型已安装")
    print("   • 已授予终端辅助功能权限")
    print()
    
    # 测试参数
    test_cases = [
        {
            "app_name": "Finder",
            "instruction": "点击屏幕上可见的任意一个窗口或按钮"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n[测试 {i}]")
        print(f"应用: {test_case['app_name']}")
        print(f"指令: {test_case['instruction']}")
        print()
        
        try:
            print("⏳ 执行中...")
            result = click_by_vision(
                app_name=test_case['app_name'],
                instruction=test_case['instruction']
            )
            
            print("\n✅ 执行完成:")
            print(result)
            print("-" * 60)
            
        except Exception as e:
            print(f"\n❌ 执行出错: {e}")
            import traceback
            traceback.print_exc()
            print("-" * 60)

if __name__ == "__main__":
    print()
    print("💡 说明:")
    print("   本脚本直接调用 Vision MCP 中的函数")
    print("   用于测试视觉识别和点击功能")
    print()
    
    asyncio.run(main())
