@echo off
chcp 65001 > nul

echo 正在启动Flask图像处理API服务...

:: 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python
    pause
    exit /b 1
)

:: 检查并安装依赖
echo 检查依赖包...
if exist "..\requirement.txt" (
    pip install -r ..\requirement.txt
) else (
    echo 警告: 未找到requirement.txt文件
)

:: 设置环境变量
set FLASK_APP=app.py
set FLASK_ENV=development

:: 启动Flask应用
echo 启动Flask服务 (http://localhost:5000)...
python app.py

pause
