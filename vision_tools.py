import pyautogui
import base64
import requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import json
import re
import subprocess
import os
import sys
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug.log")

def debug(*args, **kwargs):
    msg = " ".join(str(a) for a in args)
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line, file=sys.stderr, **kwargs)
    # 同时写入日志文件
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

debug("🔥 vision_tools LOADED")

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "vision-click"

# 获取当前脚本的目录，用于保存调试图片
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def take_screenshot() -> tuple[str, dict]:
    """返回 base64 图片 + 屏幕信息"""
    path = os.path.join(SCRIPT_DIR, "debug_screen.png")
    
    # 运行 screencapture 并等待完成
    result = subprocess.run(["screencapture", "-x", path], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"screencapture 失败: {result.stderr}")
    
    # 检查文件是否生成
    if not os.path.exists(path):
        raise FileNotFoundError(f"截图文件生成失败: {path}")
    
    # 获取屏幕逻辑尺寸 (pyautogui 坐标系统)
    screen_w, screen_h = pyautogui.size()
    
    # 读取截图实际尺寸 (可能是Retina分辨率)
    with Image.open(path) as img:
        img_w, img_h = img.size
    
    with open(path, "rb") as f:
        img_bytes = f.read()
    
    # 计算缩放比例
    scale = img_w / screen_w
    
    metadata = {
        "screen_size": (screen_w, screen_h),
        "image_size": (img_w, img_h),
        "scale": scale
    }
    
    debug(f"📸 截图信息:")
    debug(f"   - 屏幕逻辑尺寸: {screen_w}x{screen_h}")
    debug(f"   - 图片实际尺寸: {img_w}x{img_h}")
    debug(f"   - Retina 缩放: {scale}x")
    debug(f"   - 保存路径: {path}")
    
    return base64.b64encode(img_bytes).decode("utf-8"), metadata

def visualize_click(img_b64: str, img_x: int, img_y: int, screen_x: int, screen_y: int, metadata: dict):
    """在截图上标记点击位置并保存 (使用图片坐标系)"""
    save_path = os.path.join(SCRIPT_DIR, "debug_with_mark.png")
    
    try:
        debug(f"\n🎨 生成调试标记图...")
        debug(f"   - 图片坐标: ({img_x}, {img_y})")
        debug(f"   - 屏幕坐标: ({screen_x}, {screen_y})")
        
        # 解码图片
        img_bytes = base64.b64decode(img_b64)
        img = Image.open(BytesIO(img_bytes))
        draw = ImageDraw.Draw(img)
        
        # 画红色十字
        size = 50
        draw.line([(img_x-size, img_y), (img_x+size, img_y)], fill="red", width=6)
        draw.line([(img_x, img_y-size), (img_x, img_y+size)], fill="red", width=6)
        
        # 画大圆圈
        r = 25
        draw.ellipse([img_x-r, img_y-r, img_x+r, img_y+r], outline="red", width=5)
        
        # 画小圆点（精确中心）
        r2 = 5
        draw.ellipse([img_x-r2, img_y-r2, img_x+r2, img_y+r2], fill="red")
        
        # 添加文字标注（坐标信息）
        try:
            # 尝试使用系统字体
            font_size = 30
            # macOS 系统字体路径
            font_paths = [
                "/System/Library/Fonts/Helvetica.ttc",
                "/System/Library/Fonts/Supplemental/Arial.ttf",
            ]
            font = None
            for font_path in font_paths:
                if os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, font_size)
                    break
            
            if font:
                text = f"图片坐标: ({img_x}, {img_y})\n屏幕坐标: ({screen_x}, {screen_y})"
                # 在十字上方显示文字
                text_y = img_y - size - 80
                if text_y < 0:
                    text_y = img_y + size + 20
                
                # 画白色背景
                bbox = draw.textbbox((img_x - 150, text_y), text, font=font)
                draw.rectangle(bbox, fill="white", outline="red", width=2)
                draw.text((img_x - 150, text_y), text, fill="red", font=font)
        except Exception as e:
            debug(f"   ⚠️  添加文字失败: {e}")
        
        # 保存图片
        img.save(save_path, "PNG")
        debug(f"   ✅ 调试图已保存: {save_path}")
        
        # 验证文件确实被保存了
        if os.path.exists(save_path):
            file_size = os.path.getsize(save_path)
            debug(f"   ✅ 文件大小: {file_size / 1024:.1f} KB")
            return True
        else:
            debug(f"   ❌ 文件保存失败!")
            return False
            
    except Exception as e:
        debug(f"   ❌ 可视化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def is_location_query(instruction: str) -> bool:
    """判断是否是查询位置的问题"""
    location_keywords = ["位置", "在哪", "哪里", "location", "where"]
    for keyword in location_keywords:
        if keyword in instruction.lower():
            return True
    return False

def ask_vision_model(img_b64: str, instruction: str, metadata: dict):
    """调用视觉模型分析截图，返回应该点击的坐标"""
    img_w, img_h = metadata["image_size"]
    screen_w, screen_h = metadata["screen_size"]
    scale = metadata["scale"]
    
    is_query = is_location_query(instruction)
    
    if is_query:
        prompt = f"""分析这张 {img_w}x{img_h} 的截图。

用户要求: {instruction}

找到屏幕上该文本内容，返回其中心位置的坐标JSON:
{{"x": 数字, "y": 数字}}

找不到时: {{"x": -1, "y": -1}}"""
    else:
        prompt = f"""分析这张 {img_w}x{img_h} 的截图。

用户要求: {instruction}

直接返回JSON坐标，不要文字描述:
{{"x": 数字, "y": 数字}}

找不到时: {{"x": -1, "y": -1}}"""
    
    payload = {
        "model": MODEL,
        "messages": [{
            "role": "user",
            "content": prompt,
            "images": [img_b64]
        }],
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0,
            "num_predict": 100,
            "no_thinking": True
        }
    }
    
    model_response = ""
    
    try:
        debug(f"🧠 正在调用视觉模型...")
        debug(f"📤 发送的 payload: {json.dumps(payload, indent=2)}")
        res = requests.post(OLLAMA_URL, data=json.dumps(payload), headers={"Content-Type": "application/json"}, timeout=120)
        debug(f"📡 HTTP 状态码: {res.status_code}")
        debug(f"📡 响应内容: {res.text}")
        res.raise_for_status()
        data = res.json()
        debug(f"📦 解析后的 data: {json.dumps(data, indent=2)}")
        
        # 提取模型回复 (content 或 thinking)
        message_data = data.get("message", {})
        model_response = message_data.get("content", "") or message_data.get("thinking", "") or data.get("response", "")
        debug(f"🤖 模型原始回复: {model_response}")
        
        # 检查回复是否为空
        if not model_response or not model_response.strip():
            debug("❌ 模型返回为空")
            return None, model_response
        
        # 解析 JSON (支持多种格式)
        text = model_response.strip()
        debug(f"🔍 待解析文本长度: {len(text)}")
        
        # 移除 markdown 代码块
        text = text.replace("```json", "").replace("```", "").strip()
        
        # 尝试直接解析整个回复为 JSON
        try:
            coords = json.loads(text)
            if isinstance(coords, dict) and "x" in coords and "y" in coords:
                debug(f"✅ 直接解析 JSON 成功: {coords}")
            else:
                raise ValueError("JSON 不是坐标格式")
        except Exception as e:
            # 尝试用正则提取 JSON 对象
            match = re.search(r'\{[^}]*"x"[^}]*"y"[^}]*\}', text)
            if not match:
                debug(f"❌ 模型没有返回坐标JSON")
                debug(f"   完整回复: {text[:500]}")
                return None, model_response
            try:
                coords = json.loads(match.group())
            except json.JSONDecodeError as e:
                debug(f"❌ JSON 解析失败: {e}")
                return None, model_response
        
        if coords["x"] is None or coords["y"] is None:
            debug("❌ 模型表示找不到目标")
            return None, model_response
        
        # 提取图片坐标系的坐标
        img_x = int(coords["x"])
        img_y = int(coords["y"])
        
        # 验证坐标在图片范围内
        if not (0 <= img_x <= img_w and 0 <= img_y <= img_h):
            debug(f"❌ 坐标超出范围: ({img_x}, {img_y}), 图片是 {img_w}x{img_h}")
            return None, model_response
        
        # ⚠️ 关键: 将图片坐标转换为屏幕逻辑坐标
        screen_x = int(img_x / scale)
        screen_y = int(img_y / scale)
        
        debug(f"📍 坐标转换:")
        debug(f"   - 图片坐标: ({img_x}, {img_y})")
        debug(f"   - 屏幕坐标: ({screen_x}, {screen_y})")
        debug(f"   - 缩放比例: {scale}")
        
        # 验证转换后的坐标
        if not (0 <= screen_x <= screen_w and 0 <= screen_y <= screen_h):
            debug(f"❌ 转换后坐标超出屏幕: ({screen_x}, {screen_y}), 屏幕是 {screen_w}x{screen_h}")
            return None, model_response
        
        # 🔥 关键修复: 在返回前立即生成可视化图（传入所有需要的参数）
        debug(f"\n🎨 开始生成调试标记图...")
        success = visualize_click(img_b64, img_x, img_y, screen_x, screen_y, metadata)
        
        if success:
            debug(f"✅ 调试图生成成功!")
        else:
            debug(f"⚠️  调试图生成失败，但继续执行点击")
        
        # 返回屏幕逻辑坐标
        return (screen_x, screen_y), model_response
        
    except Exception as e:
        debug(f"❌ 视觉模型调用失败: {e}")
        import traceback
        traceback.print_exc()
        return None, model_response
