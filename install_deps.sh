#!/bin/bash

echo "================================================"
echo "📦 安装 Vision MCP 依赖"
echo "================================================"
echo

# 检查 Homebrew
if ! command -v brew &> /dev/null; then
    echo "❌ 未安装 Homebrew"
    echo "请先安装: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
    exit 1
fi

echo "✅ Homebrew 已安装"
echo

# 安装 Python (如果需要)
echo "[1/3] 检查 Python..."
if ! command -v python3 &> /dev/null; then
    echo "→ 安装 Python3..."
    brew install python3
else
    echo "✅ Python3 已安装"
fi
echo

# 安装 cliclick (推荐)
echo "[2/3] 检查 cliclick..."
if ! command -v cliclick &> /dev/null; then
    echo "→ 安装 cliclick..."
    brew install cliclick
else
    echo "✅ cliclick 已安装"
fi
echo

# 安装 Python 包
echo "[3/3] 安装 Python 依赖..."
python3 -m pip install --user pyautogui pillow requests || {
    echo "⚠️  系统 Python 安装失败，尝试 Homebrew Python..."
    brew install python3
    /opt/homebrew/bin/python3 -m pip install pyautogui pillow requests
}

# 安装 fastmcp (可能需要特殊处理)
echo
echo "安装 FastMCP..."
python3 -m pip install --user fastmcp || {
    echo "⚠️  FastMCP 安装失败，尝试从 git 安装..."
    python3 -m pip install --user git+https://github.com/jlowin/fastmcp.git
}

echo
echo "================================================"
echo "✅ 安装完成!"
echo "================================================"
echo
echo "下一步: python3 diagnose.py"
echo
