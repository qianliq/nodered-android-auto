

# Node-RED Android 自动化助手

本项目通过 Node-RED + Flask 后端，实现对安卓设备的自动化控制、图像识别、智能对话等功能。

## 🗂️ 项目结构

```
nodered-android-automate/
├── backend/                 # Flask后端服务
│   ├── app.py              # 主应用入口
│   ├── config.py           # 配置管理
│   ├── apis/               # API模块目录
│   │   ├── health.py       # 健康检查
│   │   ├── ocr.py          # OCR识别
│   │   ├── find_text.py    # 文字查找
│   │   ├── find_red_point.py # 红色点检测
│   │   ├── find_image.py   # 图像匹配
│   │   ├── ai_match.py     # AI智能匹配
│   │   └── utils.py        # 工具函数
│   └── replies_data.json   # AI回复数据库
├── docs/                   # 文档目录
│   ├── api-documentation.md # API详细文档
│   ├── nodered-api-guide.md # Node-RED集成指南
│   ├── nodered-quick-guide.md # 快速使用指南
│   ├── nodered-flow-explanations.md # 流程详细说明
│   └── nodered-flows/      # Node-RED流程文件
│       ├── 01-init-globals.json # 全局变量初始化
│       ├── 02-health-check.json # 健康检查
│       ├── 03-image-process.json # 图像处理（独立）
│       └── 04-ai-chat.json # AI智能聊天
├── workingdir/             # 工作目录
│   ├── photo/             # 模板图片存放
│   └── tmp/               # 临时文件
├── requirements.txt        # Python依赖包
├── start.sh               # 启动脚本
└── README.md              # 项目说明
```

---

## 🛠️ 前提准备

1. **安装 Node.js 和 Node-RED**
    
    - [Node.js 官网](https://nodejs.org/zh-cn/)
    - [Node-RED 官网](https://nodered.org/docs/getting-started/)
    - 安装完成后，命令行输入 `node-red` 启动 Node-RED
    
2. **安卓设备准备**
    - 安卓手机安装 [adekeyboard](https://github.com/zhangyiming748/adekeyboard)（支持ADB输入）
    - 手机开发者选项开启，USB调试打开
    - 电脑连接手机，命令行输入：
      ```powershell
      adb devices
      ```
      能看到设备序列号即连接正常

3. **Python后端环境**
    - 安装 Python 3.8 及以上
    - 安装依赖：
      ```powershell
      pip install -r requirements.txt
      ```

---

## ⚙️ 配置后端并启动

1. 编辑 `backend/config.py`，根据需要配置 OpenAI/通义千问等参数
2. 启动后端服务：
    ```powershell
    cd backend
    python app.py
    ```
    启动成功后，访问 http://localhost:5000/health 检查服务状态

---

## 📥 导入Node-RED流程

1. 打开浏览器访问 [http://localhost:1880](http://localhost:1880)
2. 进入Node-RED编辑器，点击右上角菜单 → Import
3. 选择 `docs/nodered-flows/` 目录下最新的 `.json` 文件（如 01-init-globals.json、03-image-process.json、04-ai-chat.json 等）
4. 导入后，点击左上角 Deploy 部署

---

## 🚀 快速使用

- 先运行“全局变量初始化”流程，设置API地址等参数
- 运行“健康检查”流程，确认后端服务可用
- 运行“图像处理”、“AI对话”等流程，体验自动化与智能识别
- 可在Node-RED中直接编辑和扩展流程，实现更多自定义自动化

---

## ✨ 主要功能简介

- **图像识别**：OCR、找文字、找红点、模板匹配
- **AI对话**：支持通义千问/OpenAI智能回复，支持自定义回复库
- **安卓自动化**：通过ADB+adekeyboard实现自动输入、点击、滑动等
- **流程可视化**：所有自动化逻辑均可在Node-RED中拖拽、编辑、组合

---

### 🤔 常见问题

- **后端无法访问？** 检查Python服务是否启动，端口是否被占用
- **ADB无法识别设备？** 检查数据线、驱动、手机USB调试是否开启
- **Node-RED流程报错？** 检查API地址、流程参数、后端服务状态

---

## 📚 参考文档

- [Node-RED官方文档](https://nodered.org/docs/)
- [adekeyboard项目](https://github.com/zhangyiming748/adekeyboard)
- 项目内 `docs/` 目录下有详细API说明、流程说明、快速指南

---

## 🎉 现在你可以开始用Node-RED+安卓自动化啦！

如有问题，欢迎提issue或查阅项目内文档。
