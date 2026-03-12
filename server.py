from mcp.server.fastmcp import FastMCP
from vision_tools import take_screenshot, ask_vision_model
from desktop_control import click_position, activate_app
import time
import traceback
import json
import sys
import subprocess

def debug(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

mcp = FastMCP("Vision Desktop Agent")

def extract_app_name(instruction: str) -> str | None:
    """从指令中提取应用名称"""
    # 常见应用名称
    common_apps = [
        "微信", "WeChat", "QQ", "钉钉", "DingTalk", "飞书", "Slack",
        "Safari", "Chrome", "Firefox", "Edge", "浏览器",
        "Finder", "访达", "VS Code", "Xcode", "PyCharm",
        "Notion", "Obsidian", "Notes", "备忘录",
        "Music", "Spotify", "网易云音乐", "QQ音乐",
        "Mail", "邮件", "Outlook", "企业微信",
        "WeCom", "企业微信", "Discord", "Telegram","Ollama"
    ]
    
    for app in common_apps:
        if app.lower() in instruction.lower():
            # 映射中文名到英文名
            mapping = {
                "微信": "WeChat",
                "访达": "Finder",
                "钉钉": "DingTalk",
                "飞书": "Feishu",
                "浏览器": "Safari",
                "备忘录": "Notes",
                "网易云音乐": "Music",
                "QQ音乐": "Music",
                "邮件": "Mail",
                "企业微信": "WeCom",
            }
            return mapping.get(app, app)
    return None

def needs_vision(instruction: str) -> bool:
    """判断指令是否需要视觉识别（点击/查找位置）"""
    click_keywords = ["点击", "click", "打开", "选择", "select", "按", "press"]
    location_keywords = ["位置", "在哪", "哪里", "location", "where"]
    
    for keyword in click_keywords + location_keywords:
        if keyword in instruction.lower():
            return True
    return False

def is_location_query(instruction: str) -> bool:
    """判断是否是查询位置的问题"""
    location_keywords = ["位置", "在哪", "哪里", "location", "where"]
    for keyword in location_keywords:
        if keyword in instruction.lower():
            return True
    return False

def is_app_running(app_name: str) -> bool:
    """检查应用是否已经在运行"""
    script = f'''
    tell application "System Events"
        if exists process "{app_name}" then
            return true
        else
            return false
        end if
    end tell
    '''
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return result.returncode == 0 and "true" in result.stdout.lower()

def activate_app_wrapper(app_name: str):
    """激活应用并将其窗口置顶到最前面"""
    debug(f"🔧 正在激活应用: {app_name}")
    
    # 先检查应用是否已打开
    is_running = is_app_running(app_name)
    debug(f"   应用状态: {'已打开' if is_running else '未打开'}")
    
    if not is_running:
        debug(f"   📥 启动应用...")
        subprocess.run(["open", "-a", app_name], capture_output=True)
        time.sleep(2.0)
    else:
        debug(f"   📌 应用已打开，置顶窗口...")
    
    # 调用 desktop_control 的 activate_app
    from desktop_control import activate_app as dc_activate_app
    dc_activate_app(app_name)
    
    debug(f"✅ 激活完成")

@mcp.tool()
def click_by_vision(instruction: str) -> str:
    """
    使用视觉AI识别并点击屏幕上的UI元素
    
    参数:
        instruction: 用自然语言描述要点击什么，例如 "打开微信点击第一个文件"
    
    返回:
        操作结果描述
    """
    try:
        debug("="*60)
        debug(f"🎯 开始执行点击任务")
        debug(f"   指令: {instruction}")
        debug("="*60)
        
        # 步骤 1: 提取并激活应用
        app_name = extract_app_name(instruction)
        debug(f"🔍 识别的应用: {app_name}")
        if app_name:
            debug(f"\n[1/4] 🟢 激活并置顶应用: {app_name}")
            activate_app_wrapper(app_name)
            debug("⏳ 等待应用加载...")
            time.sleep(2.0)
        else:
            debug(f"\n[1/4] ⚠️ 未识别到应用名称")
        
        # 步骤 2: 判断是否需要视觉识别
        if not needs_vision(instruction):
            debug(f"\n[2/4] ⏭️ 无需视觉识别，跳过截图")
            debug("\n" + "="*60)
            debug("✅ 任务完成! (仅激活应用)")
            debug("="*60)
            return json.dumps({
                "success": True,
                "message": f"已激活应用: {app_name or '当前应用'}",
                "action": "activate_only"
            })
        
        # 步骤 3: 截取屏幕
        debug(f"\n[2/4] 📸 截取屏幕...")
        img_b64, metadata = take_screenshot()
        
        if not img_b64 or len(img_b64) < 1000:
            return json.dumps({"success": False, "error": "截图失败，图片数据异常"})
        
        # 步骤 4: AI 视觉分析
        debug(f"\n[3/4] 🧠 AI 分析中...")
        result, model_response = ask_vision_model(img_b64, instruction, metadata)
        
        if not result:
            return json.dumps({
                "success": False,
                "error": "AI 无法识别目标位置"
            })
        
        x, y = result
        screen_w, screen_h = metadata["screen_size"]
        
        # 最终安全检查
        if not (0 <= x <= screen_w and 0 <= y <= screen_h):
            return json.dumps({
                "success": False,
                "error": f"坐标无效: ({x}, {y})",
                "screen_size": f"{screen_w}x{screen_h}"
            })
        
        # 步骤 5: 执行点击或返回位置
        if is_location_query(instruction):
            debug(f"\n[4/4] 📍 查询位置，不执行点击")
            debug("\n" + "="*60)
            debug("✅ 位置查询完成!")
            debug("="*60)
            return json.dumps({
                "success": True,
                "message": f"该内容位于坐标 ({x}, {y})",
                "x": x,
                "y": y,
                "screen_size": f"{screen_w}x{screen_h}"
            })
        
        debug(f"\n[4/4] 🎯 执行点击...")
        click_position(x, y)
        
        debug("\n" + "="*60)
        debug("✅ 任务完成!")
        debug("="*60)
        
        return json.dumps({
            "success": True,
            "message": f"成功点击坐标 ({x}, {y})",
            "x": x,
            "y": y,
            "screen_size": f"{screen_w}x{screen_h}",
            "debug_image": "debug_with_mark.png"
        })
        
    except Exception as e:
        traceback.print_exc()
        return json.dumps({
            "success": False,
            "error": f"执行出错: {str(e)}",
            "detail": "详细错误请查看终端输出"
        })

if __name__ == "__main__":
    debug("🚀 Vision MCP Server 启动中...")
    debug()
    
    debug("✅ 服务器就绪，等待客户端连接...")
    debug()
    
    mcp.run()
