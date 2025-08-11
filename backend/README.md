# Flask 图像处理 API 文档

## 概述

这是一个基于Flask的图像处理API服务，提供文字查找、红色点检测、OCR识别、图像匹配和AI智能回答匹配等功能。

## 项目结构

```
backend/
├── app.py                  # 主应用文件
├── config.py               # 配置文件
├── replies_data.json       # AI回答数据文件
├── apis/                   # API模块目录
│   ├── __init__.py
│   ├── utils.py           # 工具函数
│   ├── health.py          # 健康检查API
│   ├── find_text.py       # 文字查找API
│   ├── find_red_point.py  # 红色点检测API
│   ├── ocr.py             # OCR识别API
│   ├── find_image.py      # 图像匹配API
│   └── ai_match.py        # AI智能匹配API
├── start.bat              # Windows启动脚本
├── start.sh               # Linux/Mac启动脚本
├── test_api.py            # API测试脚本
└── README.md              # 项目文档
```

## 基础信息

- **基础URL**: `http://localhost:5000`
- **Content-Type**: `application/json`
- **响应格式**: 统一的JSON格式

## 统一响应格式

所有API都返回以下格式的JSON响应：

```json
{
    "success": true/false,
    "message": "描述信息",
    "data": {
        // 具体数据内容
    }
}
```

## API接口

### 1. 健康检查

**接口**: `GET /api/health`

**描述**: 检查服务是否正常运行

**响应示例**:
```json
{
    "success": true,
    "message": "服务正常运行",
    "data": {
        "status": "healthy"
    }
}
```

### 2. 查找文字API

**接口**: `POST /api/find-text`

**描述**: 在图像中查找指定文字，返回文字位置坐标

**请求参数**:
```json
{
    "image": "base64编码的图像字符串",
    "text": "要查找的文字"
}
```

**参数说明**:
- `image` (必填): base64编码的图像，支持data:image/xxx;base64,前缀
- `text` (必填): 要在图像中查找的文字内容

**响应示例**:
```json
{
    "success": true,
    "message": "文字查找完成，找到文字: 登录",
    "data": {
        "found": true,
        "coordinates": {
            "x": 150,
            "y": 200
        },
        "search_text": "登录"
    }
}
```

### 3. 找红色点API

**接口**: `POST /api/find-red-point`

**描述**: 在指定区域内查找红色点，返回红色点位置

**请求参数**:
```json
{
    "image": "base64编码的图像字符串",
    "region": {
        "left": 0,
        "right": 100,
        "top": 0,
        "bottom": 100
    }
}
```

**参数说明**:
- `image` (必填): base64编码的图像
- `region` (可选): 搜索区域，使用百分比表示
  - `left`: 左边界百分比 (0-100)
  - `right`: 右边界百分比 (0-100)
  - `top`: 上边界百分比 (0-100)
  - `bottom`: 下边界百分比 (0-100)
  - 默认值: 全图搜索

**响应示例**:
```json
{
    "success": true,
    "message": "红色点查找完成，找到红色点",
    "data": {
        "found": true,
        "coordinates": {
            "x": 300,
            "y": 250
        },
        "search_region": {
            "left": 0,
            "right": 100,
            "top": 0,
            "bottom": 100
        }
    }
}
```

### 4. OCR识别API

**接口**: `POST /api/ocr`

**描述**: 对图像进行OCR文字识别，返回所有识别到的文字及其位置

**请求参数**:
```json
{
    "image": "base64编码的图像字符串"
}
```

**参数说明**:
- `image` (必填): base64编码的图像

**响应示例**:
```json
{
    "success": true,
    "message": "OCR识别完成，识别到3个文本区域",
    "data": {
        "results": [
            {
                "text": "用户名",
                "confidence": 0.95,
                "bbox": {
                    "x1": 100,
                    "y1": 150,
                    "x2": 160,
                    "y2": 180
                },
                "center": {
                    "x": 130,
                    "y": 165
                }
            }
        ],
        "total_count": 3
    }
}
```

**返回数据说明**:
- `text`: 识别到的文字内容
- `confidence`: 识别置信度 (0-1)
- `bbox`: 文字边界框坐标
- `center`: 文字中心点坐标

### 5. 找图片API

**接口**: `POST /api/find-image`

**描述**: 使用模板匹配在图像中查找指定的子图像

**请求参数**:
```json
{
    "image": "base64编码的图像字符串",
    "template_path": "模板图片的本地路径",
    "threshold": 0.8
}
```

**参数说明**:
- `image` (必填): base64编码的图像
- `template_path` (必填): 要查找的模板图片的本地文件路径
- `threshold` (可选): 匹配阈值 (0-1)，默认0.8

**响应示例**:
```json
{
    "success": true,
    "message": "图像匹配完成，找到匹配的图像",
    "data": {
        "found": true,
        "coordinates": {
            "x": 400,
            "y": 300
        },
        "match_value": 0.92,
        "threshold": 0.8,
        "template_path": "/path/to/template.png"
    }
}
```

**返回数据说明**:
- `found`: 是否找到匹配的图像
- `coordinates`: 匹配图像的中心坐标
- `match_value`: 匹配度值 (0-1)
- `threshold`: 使用的匹配阈值

### 6. AI智能匹配回答API

**接口**: `POST /api/ai-match`

**描述**: 使用OpenAI API根据对话内容智能匹配合适的回答

**请求参数**:
```json
{
    "context": "对话内容，可以包含center标记",
    "api_key": "OpenAI API密钥（可选）",
    "base_url": "OpenAI API基础URL（可选）",
    "model": "使用的模型名称（可选）"
}
```

**参数说明**:
- `context` (必填): 需要匹配回答的对话内容
- `api_key` (可选): OpenAI API密钥，未提供时使用配置文件中的默认值
- `base_url` (可选): OpenAI API基础URL，未提供时使用配置文件中的默认值
- `model` (可选): 使用的AI模型，未提供时使用配置文件中的默认值

**响应示例**:
```json
{
    "success": true,
    "message": "AI匹配完成",
    "data": {
        "matched_reply": "你好！很高兴为您服务。",
        "context": "用户说：你好",
        "model_used": "qwen-plus",
        "total_replies": 10
    }
}
```

### 7. 获取回答数据API

**接口**: `GET /api/ai-match/replies`

**描述**: 获取当前配置的所有回答数据

**响应示例**:
```json
{
    "success": true,
    "message": "获取回答数据成功",
    "data": {
        "replies": [
            {
                "scene": "问候语",
                "keywords": ["你好", "hi", "hello"],
                "reply": "你好！很高兴为您服务。"
            }
        ]
    }
}
```

### 8. 更新回答数据API

**接口**: `POST /api/ai-match/replies`

**描述**: 更新回答数据配置

**请求参数**:
```json
{
    "replies": [
        {
            "scene": "场景描述",
            "keywords": ["关键词1", "关键词2"],
            "reply": "对应的回复内容"
        }
    ]
}
```

**参数说明**:
- `replies` (必填): 回答数据数组
  - `scene`: 场景描述
  - `keywords`: 触发关键词列表
  - `reply`: 对应的回复内容

## 配置说明

### 环境变量配置

可以通过环境变量配置OpenAI相关参数：

```bash
# OpenAI配置
export OPENAI_API_KEY="your-openai-api-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"
export OPENAI_MODEL="qwen-plus"

# Flask配置
export SECRET_KEY="your-secret-key"
```

### 回答数据文件

回答数据存储在 `replies_data.json` 文件中，格式如下：

```json
{
  "replies": [
    {
      "scene": "问候语",
      "keywords": ["你好", "hi", "hello"],
      "reply": "你好！很高兴为您服务。"
    }
  ]
}
```

## 错误处理

当API调用失败时，会返回包含错误信息的响应：

```json
{
    "success": false,
    "message": "具体的错误描述",
    "data": null
}
```

## 使用示例

### Python示例

```python
import requests
import base64

# 读取图片并转换为base64
with open("screenshot.png", "rb") as image_file:
    encoded_string = base64.b64encode(image_file.read()).decode()

# 调用文字查找API
response = requests.post(
    "http://localhost:5000/api/find-text",
    json={
        "image": encoded_string,
        "text": "登录"
    }
)

result = response.json()
if result["success"] and result["data"]["found"]:
    x, y = result["data"]["coordinates"]["x"], result["data"]["coordinates"]["y"]
    print(f"找到文字，坐标: ({x}, {y})")

# 调用AI匹配API
ai_response = requests.post(
    "http://localhost:5000/api/ai-match",
    json={
        "context": "用户说：你好，有什么可以帮忙的吗？",
        "api_key": "your-api-key",
        "base_url": "https://api.openai.com/v1"
    }
)

ai_result = ai_response.json()
if ai_result["success"]:
    print(f"AI回复: {ai_result['data']['matched_reply']}")
```

### JavaScript示例

```javascript
// AI匹配示例
async function aiMatch(context) {
    const response = await fetch("http://localhost:5000/api/ai-match", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            context: context,
            api_key: "your-api-key"
        })
    });
    
    const result = await response.json();
    console.log("AI匹配结果:", result);
}

// 更新回答数据示例
async function updateReplies() {
    const newReplies = {
        replies: [
            {
                scene: "自定义问候",
                keywords: ["嗨", "哈喽"],
                reply: "嗨！有什么我可以帮助您的吗？"
            }
        ]
    };
    
    const response = await fetch("http://localhost:5000/api/ai-match/replies", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(newReplies)
    });
    
    const result = await response.json();
    console.log("更新结果:", result);
}
```

## Node-RED集成

### 快速开始

1. **设置全局变量**：
```javascript
// 在Node-RED的Function节点中执行
global.set("API_URL", "http://localhost:5000/api");
global.set("OPENAI_API_KEY", "sk-b59a99fdf7044198a7a52e8e1150e4da");
global.set("OPENAI_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1");
```

2. **基础API调用模板**：
```javascript
// HTTP请求准备
const apiUrl = global.get("API_URL");
msg.url = `${apiUrl}/health`;
msg.method = "GET";
return msg;
```

3. **响应处理模板**：
```javascript
// 统一响应处理
if (msg.payload.success) {
    node.status({fill:"green", shape:"dot", text:"成功"});
    msg.data = msg.payload.data;
} else {
    node.status({fill:"red", shape:"dot", text:"失败"});
    msg.error = msg.payload.message;
}
return msg;
```

### 预制流程

项目提供了完整的Node-RED流程文件，位于 `docs/nodered-flows/` 目录：

- `01-init-globals.json` - 初始化配置
- `02-health-check.json` - 健康检查
- `03-image-process.json` - 图像处理流程
- `04-ai-chat.json` - AI对话功能

### 详细文档

完整的Node-RED使用指南请参考：
- [Node-RED API调用指南](../docs/nodered-api-guide.md)
- [Node-RED快速使用指南](../docs/nodered-quick-guide.md)

## 部署说明

1. 安装依赖:
```bash
pip install -r requirement.txt
```

2. 启动服务:
```bash
cd backend
python app.py
```

3. 服务将在 `http://localhost:5000` 启动

## 注意事项

1. 图像base64字符串支持data:image/xxx;base64,前缀，也可以直接传入base64编码
2. 模板图片路径必须是服务器本地可访问的文件路径
3. OCR功能首次使用时会下载语言模型，请确保网络连接正常
4. 红色点检测的颜色范围可以根据实际需求在代码中调整
5. 所有坐标都是相对于原始图像的像素坐标
6. AI匹配功能需要有效的OpenAI API密钥
7. 回答数据文件可以通过API动态更新，无需重启服务
