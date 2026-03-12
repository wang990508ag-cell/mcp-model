#!/usr/bin/env python3
"""
Vision MCP 客户端 - 交互式版本
用于连接本地 MCP 服务器并调用视觉点击工具
"""

import asyncio
import sys
import os
from pathlib import Path
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


async def read_stderr_safe(stderr):
    """安全读取 stderr"""
    try:
        while True:
            line = await asyncio.wait_for(stderr.readline(), timeout=0.1)
            if line:
                print(f"\033[90m[Server] {line}\033[0m", end="", flush=True)
            else:
                break
    except asyncio.TimeoutError:
        pass
    except Exception:
        pass


async def main():
    """主函数"""
    print("=" * 60)
    print("🚀 Vision MCP 客户端")
    print("=" * 60)
    print()

    print("📡 连接到 MCP 服务器...")

    python_executable = sys.executable
    server_script = "/Users/whl/PythonProjects/AI test web/vision_mcp/server.py"

    server_params = StdioServerParameters(
        command=python_executable,
        args=[server_script],
        env={**os.environ, "PYTHONUNBUFFERED": "1"}
    )

    try:
        # 创建子进程
        proc = await asyncio.create_subprocess_exec(
            python_executable, server_script,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env={**os.environ, "PYTHONUNBUFFERED": "1"}
        )

        # 启动 stderr 读取任务
        stderr_task = asyncio.create_task(read_stderr_safe(proc.stderr))

        # 等待服务器启动
        await asyncio.sleep(1)
        
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                print("✅ 连接成功!")
                print()

                print("📋 可用工具:")
                tools = await session.list_tools()
                for tool in tools.tools:
                    print(f"   • {tool.name}")
                    print(f"     {tool.description}")
                print()

                while True:
                    print("=" * 60)
                    print("请输入要执行的操作 (输入 'quit' 退出):")
                    print()

                    user_input = input("> ").strip()
                    if not user_input:
                        continue
                    
                    if user_input.lower() in ['quit', 'exit', 'q']:
                        print("👋 再见!")
                        proc.terminate()
                        break
                    
                    print()
                    print(f"⏳ 执行中... (请观察屏幕发生的变化)")
                    print()

                    result = await session.call_tool(
                        name="click_by_vision",
                        arguments={
                            "instruction": user_input
                        }
                    )

                    print("📊 执行结果:")
                    if result.content:
                        for item in result.content:
                            if item.type == "text":
                                print(item.text)
                            else:
                                print(str(item))
                    print()

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            proc.terminate()
        except:
            pass


if __name__ == "__main__":
    print()
    print("💡 说明:")
    print("   本脚本会启动 Vision MCP 服务器")
    print("   然后你可以用自然语言描述要点击的内容")
    print()
    print("⚠️  请确保:")
    print("   • Ollama 正在运行 (ollama serve)")
    print("   • qwen3-vl:8b 模型已安装")
    print("   • 已授予终端辅助功能权限")
    print()

    asyncio.run(main())