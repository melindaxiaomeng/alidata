#!/bin/bash
echo "正在安装打包工具..."
pip3 install pyinstaller

echo "开始打包..."
# 设置本地配置目录，避免权限问题
export PYINSTALLER_CONFIG_DIR=$(pwd)/.pyinstaller_config

# 获取 pyinstaller 路径
PYINSTALLER_PATH=$(python3 -m site --user-base)/bin/pyinstaller

# 如果找不到，尝试默认路径
if [ ! -f "$PYINSTALLER_PATH" ]; then
    PYINSTALLER_PATH="pyinstaller"
fi

# 执行打包
$PYINSTALLER_PATH --onefile --windowed --name="AliLazadaConverter" ali_converter_gui.py

echo "========================================"
if [ -f "dist/AliLazadaConverter.app/Contents/MacOS/AliLazadaConverter" ]; then
    echo "✅ 打包成功！"
    echo "您的应用在: dist/AliLazadaConverter.app"
    echo "您可以直接双击运行它。"
    open dist
else
    echo "⚠️ 打包可能遇到问题，请检查上方日志。"
    echo "如果是因为缺少 Xcode 命令行工具 (xcrun error)，请先在终端运行: xcode-select --install"
    echo "或者直接使用命令运行脚本: python3 ali_converter_gui.py"
fi
echo "========================================"
