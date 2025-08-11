# Node-RED 快速使用指南

## 🚀 快速开始

### 1. 设置全局变量

在Node-RED中创建一个Function节点，添加以下代码并执行一次：

```javascript
// 设置API基础配置
global.set("API_URL", "http://localhost:5000/api");
global.set("OPENAI_API_KEY", "sk-b59a99fdf7044198a7a52e8e1150e4da");
global.set("OPENAI_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1");
global.set("OPENAI_MODEL", "qwen-plus");

msg.payload = "全局变量已设置";
return msg;
```

### 2. 健康检查

```javascript
// Function节点代码
const apiUrl = global.get("API_URL");
msg.url = `${apiUrl}/health`;
msg.method = "GET";
return msg;
```

连接到HTTP Request节点，然后用以下Function处理响应：

```javascript
// 响应处理
if (msg.payload.success) {
    node.status({fill:"green", shape:"dot", text:"服务正常"});
} else {
    node.status({fill:"red", shape:"dot", text:"服务异常"});
}
return msg;
```

## 📸 图像处理API（独立使用）

### 1. OCR文字识别（独立）

**准备请求：**
```javascript
// Function节点代码
const apiUrl = global.get("API_URL");

// 检查图像数据
if (!msg.image) {
    node.error("缺少图像数据，请设置msg.image");
    return null;
}

msg.url = `${apiUrl}/ocr`;
msg.method = "POST";
msg.headers = {"Content-Type": "application/json"};
msg.payload = {"image": msg.image};

node.status({fill:"blue", shape:"dot", text:"发送OCR请求"});
return msg;
```

**响应处理：**
```javascript
// OCR响应处理
const response = msg.payload;

if (msg.statusCode !== 200 || !response.success) {
    node.status({fill:"red", shape:"dot", text:"OCR识别失败"});
    msg.error = response.message || "OCR请求失败";
    msg.success = false;
    return msg;
}

const ocrResults = response.data.results;
const totalCount = response.data.total_count;

node.status({fill:"green", shape:"dot", text:`识别到${totalCount}个文本`});

// 提取所有文字内容
const allTexts = ocrResults.map(item => item.text);
const allCoordinates = ocrResults.map(item => ({
    text: item.text,
    confidence: item.confidence,
    center: item.center,
    bbox: item.bbox
}));

msg.ocrResults = ocrResults;
msg.allTexts = allTexts;
msg.textCoordinates = allCoordinates;
msg.totalTextCount = totalCount;
msg.success = true;

return msg;
```

### 2. 查找文字（独立）

**准备请求：**
```javascript
// Function节点代码
const apiUrl = global.get("API_URL");

// 检查必要参数
if (!msg.image) {
    node.error("缺少图像数据，请设置msg.image");
    return null;
}

if (!msg.searchText) {
    node.error("缺少查找文字，请设置msg.searchText");
    return null;
}

msg.url = `${apiUrl}/find-text`;
msg.method = "POST";
msg.headers = {"Content-Type": "application/json"};
msg.payload = {
    "image": msg.image,
    "text": msg.searchText
};

node.status({fill:"blue", shape:"dot", text:`查找文字: ${msg.searchText}`});
return msg;
```

**响应处理：**
```javascript
// 文字查找响应处理
const response = msg.payload;

if (msg.statusCode !== 200 || !response.success) {
    node.status({fill:"red", shape:"dot", text:"文字查找失败"});
    msg.error = response.message || "文字查找请求失败";
    msg.success = false;
    msg.found = false;
    return msg;
}

if (response.data.found) {
    const coordinates = response.data.coordinates;
    node.status({fill:"green", shape:"dot", text:`找到文字: (${coordinates.x}, ${coordinates.y})`});
    
    msg.found = true;
    msg.coordinates = coordinates;
    msg.searchText = response.data.search_text;
    msg.success = true;
} else {
    node.status({fill:"yellow", shape:"dot", text:"未找到指定文字"});
    msg.found = false;
    msg.coordinates = null;
    msg.searchText = response.data.search_text;
    msg.success = true;
}

return msg;
```

### 3. 查找红色点（独立）

**功能**: 在指定区域内查找红色点，**按从上到下的顺序查找，返回最上面的红色点坐标**。

**准备请求：**
```javascript
// Function节点代码
const apiUrl = global.get("API_URL");

// 检查必要参数
if (!msg.image) {
    node.error("缺少图像数据，请设置msg.image");
    return null;
}

// 默认搜索区域
const region = msg.region || {
    "left": 0,
    "right": 100,
    "top": 0,
    "bottom": 100
};

msg.url = `${apiUrl}/find-red-point`;
msg.method = "POST";
msg.headers = {"Content-Type": "application/json"};
msg.payload = {
    "image": msg.image,
    "region": region
};

node.status({fill:"blue", shape:"dot", text:"查找红色点"});
return msg;
```

**响应处理：**
```javascript
// 红色点查找响应处理
const response = msg.payload;

if (msg.statusCode !== 200 || !response.success) {
    node.status({fill:"red", shape:"dot", text:"红色点查找失败"});
    msg.error = response.message || "红色点查找请求失败";
    msg.success = false;
    msg.found = false;
    return msg;
}

if (response.data.found) {
    const coordinates = response.data.coordinates;
    node.status({fill:"red", shape:"dot", text:`找到红点: (${coordinates.x}, ${coordinates.y})`});
    
    msg.found = true;
    msg.coordinates = coordinates;
    msg.searchRegion = response.data.search_region;
    msg.success = true;
} else {
    node.status({fill:"gray", shape:"dot", text:"未找到红色点"});
    msg.found = false;
    msg.coordinates = null;
    msg.searchRegion = response.data.search_region;
    msg.success = true;
}

return msg;
```

### 4. 图像匹配（独立）

**准备请求：**
```javascript
// Function节点代码
const apiUrl = global.get("API_URL");

// 检查必要参数
if (!msg.image) {
    node.error("缺少图像数据，请设置msg.image");
    return null;
}

if (!msg.templatePath) {
    node.error("缺少模板图片路径，请设置msg.templatePath");
    return null;
}

const threshold = msg.threshold || 0.8;

msg.url = `${apiUrl}/find-image`;
msg.method = "POST";
msg.headers = {"Content-Type": "application/json"};
msg.payload = {
    "image": msg.image,
    "template_path": msg.templatePath,
    "threshold": threshold
};

node.status({fill:"blue", shape:"dot", text:"图像匹配中..."});
return msg;
```

**响应处理：**
```javascript
// 图像匹配响应处理
const response = msg.payload;

if (msg.statusCode !== 200 || !response.success) {
    node.status({fill:"red", shape:"dot", text:"图像匹配失败"});
    msg.error = response.message || "图像匹配请求失败";
    msg.success = false;
    msg.found = false;
    return msg;
}

if (response.data.found) {
    const coordinates = response.data.coordinates;
    const matchValue = response.data.match_value;
    node.status({fill:"green", shape:"dot", text:`匹配成功: (${coordinates.x}, ${coordinates.y}) ${(matchValue*100).toFixed(1)}%`});
    
    msg.found = true;
    msg.coordinates = coordinates;
    msg.matchValue = matchValue;
    msg.threshold = response.data.threshold;
    msg.templatePath = response.data.template_path;
    msg.success = true;
} else {
    node.status({fill:"gray", shape:"dot", text:"未找到匹配图像"});
    msg.found = false;
    msg.coordinates = null;
    msg.matchValue = 0;
    msg.threshold = response.data.threshold;
    msg.templatePath = response.data.template_path;
    msg.success = true;
}

return msg;
```

## 📋 独立使用示例

### Inject节点配置示例

**OCR识别：**
```javascript
// Inject节点属性设置
msg.payload = "开始OCR识别";
msg.image = "your_base64_image_data_here";
```

**查找文字：**
```javascript
// Inject节点属性设置
msg.payload = "开始查找文字";
msg.image = "your_base64_image_data_here";
msg.searchText = "登录";
```

**查找红色点：**
```javascript
// Inject节点属性设置
msg.payload = "开始查找红色点";
msg.image = "your_base64_image_data_here";
msg.region = {
    "left": 25,
    "right": 75,
    "top": 25,
    "bottom": 75
};
```

**图像匹配：**
```javascript
// Inject节点属性设置
msg.payload = "开始图像匹配";
msg.image = "your_base64_image_data_here";
msg.templatePath = "../workingdir/photo/template.png";
msg.threshold = 0.8;
```

## 🤖 AI智能对话

### AI匹配回答

```javascript
// 准备AI匹配请求
const apiUrl = global.get("API_URL");
const userInput = msg.userMessage || "你好";

msg.url = `${apiUrl}/ai-match`;
msg.method = "POST";
msg.headers = {"Content-Type": "application/json"};
msg.payload = {
    "context": `用户说：${userInput}`,
    "api_key": global.get("OPENAI_API_KEY"),
    "base_url": global.get("OPENAI_BASE_URL")
};
return msg;
```

### 获取回答数据

```javascript
// 获取当前回答数据
const apiUrl = global.get("API_URL");
msg.url = `${apiUrl}/ai-match/replies`;
msg.method = "GET";
return msg;
```

### 更新回答数据

#### 方式1: 使用Template节点（推荐）

**步骤**:
1. 双击"回答数据编辑器"节点
2. 在Template编辑器中编辑JSON格式数据
3. 点击"更新回答数据"按钮

**回答数据格式**:
```json
[
    {
        "scene": "问候语",
        "keywords": ["你好", "hi", "hello", "嗨"],
        "reply": "你好！很高兴为您服务，有什么可以帮助您的吗？"
    },
    {
        "scene": "感谢",
        "keywords": ["谢谢", "thanks", "thank you", "感谢"],
        "reply": "不客气！能帮到您我很开心。"
    },
    {
        "scene": "再见",
        "keywords": ["再见", "bye", "goodbye", "拜拜"],
        "reply": "再见！祝您生活愉快！"
    }
]
```

**优点**:
- 可视化编辑，支持语法高亮
- 自动格式验证
- 批量更新数据
- 便于维护和修改

#### 方式2: 使用Function节点

```javascript
// 更新回答数据
const apiUrl = global.get("API_URL");
const newReplies = [
    {
        "scene": "自定义问候",
        "keywords": ["嗨", "哈喽"],
        "reply": "嗨！有什么我可以帮助您的吗？"
    }
];

msg.url = `${apiUrl}/ai-match/replies`;
msg.method = "POST";
msg.headers = {"Content-Type": "application/json"};
msg.payload = {"replies": newReplies};
return msg;
```

## 📋 通用响应处理

```javascript
// 通用API响应处理模板
const response = msg.payload;

if (msg.statusCode !== 200) {
    node.status({fill:"red", shape:"dot", text:`HTTP错误: ${msg.statusCode}`});
    msg.error = `HTTP请求失败: ${msg.statusCode}`;
    return msg;
}

if (!response.success) {
    node.status({fill:"red", shape:"dot", text:"API调用失败"});
    msg.error = response.message;
    return msg;
}

// 成功处理
node.status({fill:"green", shape:"dot", text:"请求成功"});
msg.data = response.data;
return msg;
```

## 🔧 实用技巧

### 1. 图像数据转换

如果您有文件路径，可以这样转换为base64：

```javascript
// 使用file节点读取图片后的处理
const fs = require('fs');
const imageBuffer = msg.payload;
const base64Image = imageBuffer.toString('base64');
msg.image = base64Image;
return msg;
```

### 2. 批量处理

```javascript
// 批量处理图像
const images = msg.payload.images; // 图像数组
const results = [];

for (let i = 0; i < images.length; i++) {
    // 设置每个图像的处理消息
    const processMsg = {
        image: images[i],
        index: i,
        total: images.length
    };
    
    // 发送到处理流程
    node.send(processMsg);
}
```

### 3. 错误重试

```javascript
// 带重试的请求处理
const maxRetries = msg.retryCount || 3;
const currentRetry = msg.currentRetry || 0;

if (msg.statusCode !== 200 && currentRetry < maxRetries) {
    msg.currentRetry = currentRetry + 1;
    node.status({fill:"yellow", shape:"dot", text:`重试 ${msg.currentRetry}/${maxRetries}`});
    
    // 延迟重试
    setTimeout(() => {
        node.send(msg);
    }, 1000 * currentRetry);
    
    return null;
}

// 处理最终结果
return msg;
```

## 📁 导入预制流程

您可以直接导入以下预制流程文件：

1. **01-init-globals.json** - 初始化全局变量
2. **02-health-check.json** - 健康检查流程
3. **03-image-process.json** - 完整图像处理流程
4. **04-ai-chat.json** - AI对话功能流程

## ⚠️ 注意事项

1. 确保Flask API服务已启动（`python app.py`）
2. 图像数据必须是base64编码格式
3. 模板图片路径必须是Flask服务器可访问的路径
4. API密钥等敏感信息建议使用环境变量
5. 大图像处理可能需要较长时间，建议设置HTTP Request节点超时
