#!/bin/bash

echo "================================================"
echo "🧪 基础功能测试 (不需要 Python 包)"
echo "================================================"
echo

# 测试 1: 截图
echo "[1/3] 测试截图功能..."
screencapture -x /tmp/test_screenshot.png
if [ -f /tmp/test_screenshot.png ]; then
    size=$(du -h /tmp/test_screenshot.png | cut -f1)
    echo "✅ 截图成功 (大小: $size)"
    echo "   文件: /tmp/test_screenshot.png"
else
    echo "❌ 截图失败"
fi
echo

# 测试 2: cliclick
echo "[2/3] 测试 cliclick..."
if command -v cliclick &> /dev/null; then
    echo "✅ cliclick 已安装"
    echo "   位置: $(which cliclick)"
    echo
    echo "   即将在 3 秒后点击屏幕中心..."
    sleep 1 && echo "   3..."
    sleep 1 && echo "   2..."
    sleep 1 && echo "   1..."
    
    # 获取屏幕尺寸并点击中心
    cliclick c:960,540
    echo "✅ 点击完成 (如果看到鼠标移动,说明功能正常)"
else
    echo "❌ cliclick 未安装"
    echo "   安装方法: brew install cliclick"
fi
echo

# 测试 3: AppleScript 点击
echo "[3/3] 测试 AppleScript 点击..."
osascript -e 'tell application "System Events" to click at {100, 100}' 2>&1
if [ $? -eq 0 ]; then
    echo "✅ AppleScript 点击功能正常"
else
    echo "⚠️  AppleScript 点击可能需要辅助功能权限"
    echo "   设置: 系统设置 → 隐私 → 辅助功能"
fi
echo

echo "================================================"
echo "测试完成"
echo "================================================"
