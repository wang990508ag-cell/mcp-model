#!/usr/bin/env python3
"""检查 vision_mcp 环境配置"""

import subprocess
import sys
import requests

def check_command(cmd, name):
    """检查命令是否可用"""
    try:
        result = subprocess.run(["which", cmd], capture_output=True)
        if result.returncode == 0:
            print(f"✅ {name} 已安装: {result.stdout.decode().strip()}")
            return True
        else:
            print(f"❌ {name} 未安装")
            return False
    except:
        print(f"❌ {name} 检查失败")
        return False

def check_python_package(package, name):
    """检查 Python 包是否安装"""
    try:
        __import__(package)
        print(f"✅ {name} 已安装")
        return True
    except ImportError:
        print(f"❌ {name} 未安装 - 运行: pip install {package}")
        return False

def check_ollama():
    """检查 Ollama 服务和模型"""
    try:
        # 检查 Ollama 是否运行
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            print("✅ Ollama 服务正在运行")
            
            # 检查模型
            models = response.json().get("models", [])
            model_names = [m["name"] for m in models]
            
            if any("qwen3-vl" in name.lower() for name in model_names):
                print("✅ qwen3-vl 模型已安装")
                return True
            else:
                print("❌ qwen3-vl 模型未安装 - 运行: ollama pull qwen3-vl:8b")
                print(f"   当前已安装: {', '.join(model_names)}")
                return False
        else:
            print("❌ Ollama 服务响应异常")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Ollama 服务未运行 - 运行: ollama serve")
        return False
    except Exception as e:
        print(f"❌ Ollama 检查失败: {e}")
        return False

def check_screen_size():
    """检查屏幕信息"""
    try:
        import pyautogui
        w, h = pyautogui.size()
        print(f"✅ 屏幕尺寸: {w}x{h}")
        return True
    except:
        print("❌ 无法获取屏幕尺寸")
        return False

def main():
    print("="*60)
    print("🔍 Vision MCP 环境检查")
    print("="*60)
    print()
    
    results = []
    
    print("[1] 检查系统命令...")
    results.append(check_command("screencapture", "screencapture"))
    results.append(check_command("osascript", "AppleScript"))
    results.append(check_command("cliclick", "cliclick (推荐)"))
    print()
    
    print("[2] 检查 Python 包...")
    results.append(check_python_package("mcp", "mcp"))
    results.append(check_python_package("pyautogui", "pyautogui"))
    results.append(check_python_package("PIL", "Pillow"))
    results.append(check_python_package("requests", "requests"))
    print()
    
    print("[3] 检查 Ollama...")
    results.append(check_ollama())
    print()
    
    print("[4] 检查屏幕信息...")
    results.append(check_screen_size())
    print()
    
    print("="*60)
    if all(results):
        print("🎉 所有检查通过! 可以运行测试了")
        print("="*60)
        print()
        print("运行: python test_client.py")
    else:
        print("⚠️  部分检查未通过，请按提示修复")
        print("="*60)
        print()
        print("💡 安装缺失组件:")
        print("   1. brew install cliclick")
        print("   2. pip install -r requirements.txt")
        print("   3. ollama serve")
        print("   4. ollama pull qwen3-vl:8b")
    print()

if __name__ == "__main__":
    main()
