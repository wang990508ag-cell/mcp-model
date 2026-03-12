import subprocess
import time
import pyautogui

def activate_app(app_name: str):
    """激活应用并置顶窗口"""
    # 方法1: open -a 强制激活
    subprocess.run(["open", "-a", app_name], capture_output=True)
    time.sleep(0.5)
    
    # 方法2: 遍历窗口，取消最小化，并提升到最前
    script = f'''
    tell application "System Events"
        tell process "{app_name}"
            -- 取消所有窗口的最小化
            set windowList to every window
            repeat with w in windowList
                set value of attribute "AXMinimized" of w to false
            end repeat
            
            -- 提升主窗口到最前
            if (count of windowList) > 0 then
                perform action "AXRaise" of window 1
            end if
        end tell
    end tell
    '''
    subprocess.run(["osascript", "-e", script], capture_output=True)
    time.sleep(0.3)

def click_position(x: int, y: int):
    """使用多种方法确保点击成功"""
    print(f"🖱️  准备点击坐标: ({x}, {y})")
    
    # 方法1: 使用 cliclick (macOS 原生工具，最可靠)
    try:
        # 检查是否安装了 cliclick
        result = subprocess.run(["which", "cliclick"], capture_output=True)
        if result.returncode == 0:
            print("✅ 使用 cliclick 点击")
            subprocess.run(["cliclick", f"c:{x},{y}"], check=True)
            time.sleep(0.3)
            return
    except Exception as e:
        print(f"⚠️  cliclick 失败: {e}")
    
    # 方法2: 使用 AppleScript (备用方案)
    try:
        print("✅ 使用 AppleScript 点击")
        script = f'''
        tell application "System Events"
            click at {{{x}, {y}}}
        end tell
        '''
        subprocess.run(["osascript", "-e", script], check=True)
        time.sleep(0.3)
        return
    except Exception as e:
        print(f"⚠️  AppleScript 失败: {e}")
    
    # 方法3: 使用 pyautogui (最后备用)
    try:
        print("✅ 使用 pyautogui 点击")
        # 先移动鼠标，让用户能看到
        pyautogui.moveTo(x, y, duration=0.3)
        time.sleep(0.2)
        # 点击
        pyautogui.click()
        time.sleep(0.3)
        print(f"✅ pyautogui 点击完成")
    except Exception as e:
        print(f"❌ pyautogui 也失败了: {e}")
        raise

def install_cliclick_if_needed():
    """检查并提示安装 cliclick"""
    result = subprocess.run(["which", "cliclick"], capture_output=True)
    if result.returncode != 0:
        print("="*60)
        print("⚠️  建议安装 cliclick 以获得最佳点击效果:")
        print("   brew install cliclick")
        print("="*60)
        return False
    return True
