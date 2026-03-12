# Vision MCP 安装和使用指南

## 1️⃣ 安装 cliclick (推荐)

cliclick 是 macOS 上最可靠的鼠标点击工具。

```bash
# 使用 Homebrew 安装
brew install cliclick
```

如果没有安装 Homebrew:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

## 2️⃣ 配置 macOS 辅助功能权限

为了让程序能控制鼠标，需要授予权限:

1. 打开 **系统设置** → **隐私与安全性** → **辅助功能**
2. 点击 **+** 添加以下程序:
   - Terminal (如果用终端运行)
   - Python (通常在 `/usr/local/bin/python3`)
   - 你的代码编辑器 (如 VS Code, PyCharm)

## 3️⃣ 安装 Python 依赖

```bash
cd '/Users/whl/PythonProjects/AI test web/vision_mcp'
pip install -r requirements.txt
```

## 4️⃣ 确保 Ollama 运行

```bash
# 启动 Ollama
ollama serve

# 在另一个终端确认模型已安装
ollama list | grep qwen3-vl
```

如果没有安装模型:
```bash
ollama pull qwen3-vl:8b
```

## 5️⃣ 运行测试

```bash
python test_client.py
```

## 🐛 调试技巧

1. **查看截图**: 检查 `debug_screen.png`
2. **查看标记**: 检查 `debug_with_mark.png` (红色标记就是AI要点击的位置)
3. **手动测试坐标**: 
   ```bash
   cliclick c:500,300  # 点击坐标 (500, 300)
   ```

## ⚙️ 点击方法优先级

程序会按顺序尝试:
1. **cliclick** (最可靠，需要安装)
2. **AppleScript** (系统自带，但需要权限)
3. **pyautogui** (备用方案)

## 常见问题

### Q: 点击没反应?
A: 检查辅助功能权限是否已授予

### Q: 坐标不准?
A: 查看 `debug_with_mark.png`，看AI标记的位置对不对

### Q: AI 找不到目标?
A: 
- 简化指令描述
- 延长等待时间 (修改 server.py 中的 sleep)
- 确保目标元素在屏幕上可见
