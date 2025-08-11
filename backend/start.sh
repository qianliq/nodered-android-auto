#!/bin/bash

# Flask API 启动脚本

echo "正在启动Flask图像处理API服务..."

# 检查Python环境
if ! command -v python &> /dev/null; then
    echo "错误: 未找到Python，请先安装Python"
    exit 1
fi

# 检查并安装依赖
echo "检查依赖包..."
if [ -f "../requirement.txt" ]; then
    pip install -r ../requirement.txt
else
    echo "警告: 未找到requirement.txt文件"
fi

# 设置环境变量
export FLASK_APP=app.py
export FLASK_ENV=development

# 启动Flask应用
echo "启动Flask服务 (http://localhost:5000)..."
python app.py
