# Node-RED API 调用指南

## 概述

本文档描述如何在Node-RED中调用Flask图像处理API服务的各个接口。

## 全局变量设置

首先在Node-RED的设置中配置全局变量：

**在Node-RED的settings.js中或通过功能节点设置：**
```javascript
// 设置全局API URL
global.set("API_URL", "http://localhost:5000/api");
```

**或者在function节点中设置：**
```javascript
// 在任意function节点中执行一次
global.set("API_URL", "http://localhost:5000/api");
msg.payload = "API_URL已设置";
return msg;
```

## API调用示例

### 1. 健康检查API

**节点配置：**
- HTTP request节点
- Method: GET
- URL: `{{global.API_URL}}/health`

**Function节点示例：**
```javascript
// 设置API URL
const apiUrl = global.get("API_URL");

msg.url = `${apiUrl}/health`;
msg.method = "GET";

return msg;
```

**响应处理：**
```javascript
// 处理健康检查响应
if (msg.payload.success) {
    node.status({fill:"green", shape:"dot", text:"服务正常"});
    msg.payload = "API服务运行正常";
} else {
    node.status({fill:"red", shape:"dot", text:"服务异常"});
    msg.payload = "API服务异常";
}
return msg;
```

### 2. 查找文字API

**Function节点准备请求：**
```javascript
// 查找文字API调用
const apiUrl = global.get("API_URL");

// 假设msg.payload包含图像的base64数据和要查找的文字
const imageBase64 = msg.payload.image || msg.image;
const searchText = msg.payload.text || msg.text || "登录";

msg.url = `${apiUrl}/find-text`;
msg.method = "POST";
msg.headers = {
    "Content-Type": "application/json"
};
msg.payload = {
    "image": imageBase64,
    "text": searchText
};

return msg;
```

**响应处理：**
```javascript
// 处理文字查找响应
const response = msg.payload;

if (response.success && response.data.found) {
    const coordinates = response.data.coordinates;
    node.status({fill:"green", shape:"dot", text:`找到文字: (${coordinates.x}, ${coordinates.y})`});
    
    // 输出坐标信息
    msg.coordinates = coordinates;
    msg.found = true;
    msg.searchText = response.data.search_text;
} else {
    node.status({fill:"yellow", shape:"dot", text:"未找到文字"});
    msg.found = false;
    msg.coordinates = null;
}

return msg;
```

### 3. 找红色点API

在图像中查找红色点的位置。**按从上到下的顺序查找，返回最上面的红色点坐标。**

**Function节点准备请求：**
```javascript
// 找红色点API调用
const apiUrl = global.get("API_URL");

// 图像数据
const imageBase64 = msg.payload.image || msg.image;

// 搜索区域（可选）
const region = msg.payload.region || {
    "left": 0,
    "right": 100,
    "top": 0,
    "bottom": 100
};

msg.url = `${apiUrl}/find-red-point`;
msg.method = "POST";
msg.headers = {
    "Content-Type": "application/json"
};
msg.payload = {
    "image": imageBase64,
    "region": region
};

return msg;
```

**响应处理：**
```javascript
// 处理红色点查找响应
const response = msg.payload;

if (response.success && response.data.found) {
    const coordinates = response.data.coordinates;
    node.status({fill:"red", shape:"dot", text:`找到红点: (${coordinates.x}, ${coordinates.y})`});
    
    msg.redPointFound = true;
    msg.redPointCoordinates = coordinates;
    msg.searchRegion = response.data.search_region;
} else {
    node.status({fill:"gray", shape:"dot", text:"未找到红色点"});
    msg.redPointFound = false;
    msg.redPointCoordinates = null;
}

return msg;
```

### 4. OCR识别API

**Function节点准备请求：**
```javascript
// OCR识别API调用
const apiUrl = global.get("API_URL");

const imageBase64 = msg.payload.image || msg.image;

msg.url = `${apiUrl}/ocr`;
msg.method = "POST";
msg.headers = {
    "Content-Type": "application/json"
};
msg.payload = {
    "image": imageBase64
};

return msg;
```

**响应处理：**
```javascript
// 处理OCR识别响应
const response = msg.payload;

if (response.success) {
    const results = response.data.results;
    const totalCount = response.data.total_count;
    
    node.status({fill:"blue", shape:"dot", text:`识别到${totalCount}个文本`});
    
    // 提取所有识别到的文字
    const allTexts = results.map(item => item.text);
    const allCoordinates = results.map(item => ({
        text: item.text,
        confidence: item.confidence,
        center: item.center,
        bbox: item.bbox
    }));
    
    msg.ocrResults = results;
    msg.allTexts = allTexts;
    msg.textCoordinates = allCoordinates;
    msg.totalTextCount = totalCount;
} else {
    node.status({fill:"red", shape:"dot", text:"OCR识别失败"});
    msg.ocrResults = [];
    msg.allTexts = [];
}

return msg;
```

### 5. 图像匹配API

**Function节点准备请求：**
```javascript
// 图像匹配API调用
const apiUrl = global.get("API_URL");

const imageBase64 = msg.payload.image || msg.image;
const templatePath = msg.payload.template_path || msg.template_path || "../workingdir/photo/template.png";
const threshold = msg.payload.threshold || msg.threshold || 0.8;

msg.url = `${apiUrl}/find-image`;
msg.method = "POST";
msg.headers = {
    "Content-Type": "application/json"
};
msg.payload = {
    "image": imageBase64,
    "template_path": templatePath,
    "threshold": threshold
};

return msg;
```

**响应处理：**
```javascript
// 处理图像匹配响应
const response = msg.payload;

if (response.success && response.data.found) {
    const coordinates = response.data.coordinates;
    const matchValue = response.data.match_value;
    
    node.status({fill:"green", shape:"dot", text:`匹配成功: (${coordinates.x}, ${coordinates.y}) 匹配度:${(matchValue*100).toFixed(1)}%`});
    
    msg.imageMatched = true;
    msg.matchCoordinates = coordinates;
    msg.matchValue = matchValue;
    msg.templatePath = response.data.template_path;
} else {
    node.status({fill:"gray", shape:"dot", text:"未找到匹配图像"});
    msg.imageMatched = false;
    msg.matchCoordinates = null;
}

return msg;
```

### 6. AI智能匹配回答API

**Function节点准备请求：**
```javascript
// AI智能匹配API调用
const apiUrl = global.get("API_URL");

const context = msg.payload.context || msg.context || msg.payload;
const apiKey = msg.payload.api_key || global.get("OPENAI_API_KEY") || "sk-b59a99fdf7044198a7a52e8e1150e4da";
const baseUrl = msg.payload.base_url || global.get("OPENAI_BASE_URL") || "https://dashscope.aliyuncs.com/compatible-mode/v1";
const model = msg.payload.model || global.get("OPENAI_MODEL") || "qwen-plus";

msg.url = `${apiUrl}/ai-match`;
msg.method = "POST";
msg.headers = {
    "Content-Type": "application/json"
};
msg.payload = {
    "context": context,
    "api_key": apiKey,
    "base_url": baseUrl,
    "model": model
};

return msg;
```

**响应处理：**
```javascript
// 处理AI匹配响应
const response = msg.payload;

if (response.success) {
    const matchedReply = response.data.matched_reply;
    const modelUsed = response.data.model_used;
    
    node.status({fill:"blue", shape:"dot", text:"AI匹配成功"});
    
    msg.aiReply = matchedReply;
    msg.originalContext = response.data.context;
    msg.modelUsed = modelUsed;
    msg.totalReplies = response.data.total_replies;
} else {
    node.status({fill:"red", shape:"dot", text:"AI匹配失败"});
    msg.aiReply = "未找到匹配内容";
}

return msg;
```

### 7. 获取回答数据API

**Function节点准备请求：**
```javascript
// 获取回答数据API调用
const apiUrl = global.get("API_URL");

msg.url = `${apiUrl}/ai-match/replies`;
msg.method = "GET";
msg.headers = {
    "Content-Type": "application/json"
};

return msg;
```

**响应处理：**
```javascript
// 处理获取回答数据响应
const response = msg.payload;

if (response.success) {
    const replies = response.data.replies;
    
    node.status({fill:"green", shape:"dot", text:`获取到${replies.length}条回答数据`});
    
    msg.repliesData = replies;
    msg.repliesCount = replies.length;
} else {
    node.status({fill:"red", shape:"dot", text:"获取回答数据失败"});
    msg.repliesData = [];
}

return msg;
```

### 8. 更新回答数据API

**Function节点准备请求：**
```javascript
// 更新回答数据API调用
const apiUrl = global.get("API_URL");

// 新的回答数据
const newReplies = msg.payload.replies || msg.replies || [
    {
        "scene": "Node-RED测试",
        "keywords": ["测试", "test"],
        "reply": "这是从Node-RED更新的测试回复"
    }
];

msg.url = `${apiUrl}/ai-match/replies`;
msg.method = "POST";
msg.headers = {
    "Content-Type": "application/json"
};
msg.payload = {
    "replies": newReplies
};

return msg;
```

**响应处理：**
```javascript
// 处理更新回答数据响应
const response = msg.payload;

if (response.success) {
    const repliesCount = response.data.replies.length;
    
    node.status({fill:"green", shape:"dot", text:`成功更新${repliesCount}条回答数据`});
    
    msg.updateSuccess = true;
    msg.updatedReplies = response.data.replies;
} else {
    node.status({fill:"red", shape:"dot", text:"更新回答数据失败"});
    msg.updateSuccess = false;
    msg.error = response.message;
}

return msg;
```

## 完整流程示例

### 图像处理流程

```javascript
// 完整的图像处理流程
const apiUrl = global.get("API_URL");

// 1. 首先进行OCR识别
msg.step = "ocr";
msg.url = `${apiUrl}/ocr`;
msg.method = "POST";
msg.headers = {"Content-Type": "application/json"};
msg.payload = {"image": msg.image};

// 保存原始图像数据供后续步骤使用
msg.originalImage = msg.image;

return msg;
```

**后续处理节点：**
```javascript
// 根据OCR结果决定下一步操作
const response = msg.payload;
const apiUrl = global.get("API_URL");

if (response.success) {
    const ocrResults = response.data.results;
    
    // 如果OCR识别到"登录"文字，查找具体位置
    const hasLogin = ocrResults.some(item => item.text.includes("登录"));
    
    if (hasLogin) {
        // 查找登录按钮的精确位置
        msg.step = "find-text";
        msg.url = `${apiUrl}/find-text`;
        msg.method = "POST";
        msg.headers = {"Content-Type": "application/json"};
        msg.payload = {
            "image": msg.originalImage,
            "text": "登录"
        };
        return msg;
    } else {
        // 查找红色点（可能是按钮）
        msg.step = "find-red-point";
        msg.url = `${apiUrl}/find-red-point`;
        msg.method = "POST";
        msg.headers = {"Content-Type": "application/json"};
        msg.payload = {
            "image": msg.originalImage,
            "region": {"left": 0, "right": 100, "top": 0, "bottom": 100}
        };
        return msg;
    }
} else {
    msg.error = "OCR识别失败";
    return msg;
}
```

### AI对话处理流程

```javascript
// AI对话处理流程
const apiUrl = global.get("API_URL");

// 1. 获取用户输入的对话内容
const userInput = msg.payload.userMessage || msg.userMessage;

// 2. 调用AI匹配API
msg.url = `${apiUrl}/ai-match`;
msg.method = "POST";
msg.headers = {"Content-Type": "application/json"};
msg.payload = {
    "context": `用户说：${userInput}`,
    "api_key": global.get("OPENAI_API_KEY") || "sk-b59a99fdf7044198a7a52e8e1150e4da",
    "base_url": global.get("OPENAI_BASE_URL") || "https://dashscope.aliyuncs.com/compatible-mode/v1"
};

// 保存原始用户输入
msg.originalUserInput = userInput;

return msg;
```

### 9. AI配置管理API

#### 9.1 设置AI配置

**Function节点准备请求：**
```javascript
// 设置AI配置API调用
const apiUrl = global.get("API_URL");

// AI配置参数
const aiConfig = {
    "api_key": msg.payload.api_key || "sk-your-api-key-here",
    "base_url": msg.payload.base_url || "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "model": msg.payload.model || "qwen-plus"
};

msg.url = `${apiUrl}/ai-match/config`;
msg.method = "POST";
msg.headers = {
    "Content-Type": "application/json"
};
msg.payload = aiConfig;

return msg;
```

**响应处理：**
```javascript
// 处理AI配置设置响应
const response = msg.payload;

if (response.success) {
    const currentConfig = response.data.current_config;
    const dynamicConfigSet = response.data.dynamic_config_set;
    
    node.status({fill:"green", shape:"dot", text:"AI配置设置成功"});
    
    msg.configSuccess = true;
    msg.currentConfig = currentConfig;
    msg.dynamicConfigSet = dynamicConfigSet;
} else {
    node.status({fill:"red", shape:"dot", text:"AI配置设置失败"});
    msg.configSuccess = false;
    msg.error = response.message;
}

return msg;
```

#### 9.2 获取AI配置

**Function节点准备请求：**
```javascript
// 获取AI配置API调用
const apiUrl = global.get("API_URL");

msg.url = `${apiUrl}/ai-match/config`;
msg.method = "GET";
msg.headers = {
    "Content-Type": "application/json"
};

return msg;
```

**响应处理：**
```javascript
// 处理获取AI配置响应
const response = msg.payload;

if (response.success) {
    const currentConfig = response.data.current_config;
    const configSource = response.data.config_source;
    
    node.status({fill:"blue", shape:"dot", text:"获取AI配置成功"});
    
    msg.currentConfig = currentConfig;
    msg.configSource = configSource;  // "dynamic" 或 "config_file"
    msg.dynamicConfigSet = response.data.dynamic_config_set;
} else {
    node.status({fill:"red", shape:"dot", text:"获取AI配置失败"});
    msg.error = response.message;
}

return msg;
```

#### 9.3 重置AI配置

**Function节点准备请求：**
```javascript
// 重置AI配置API调用
const apiUrl = global.get("API_URL");

msg.url = `${apiUrl}/ai-match/config`;
msg.method = "DELETE";
msg.headers = {
    "Content-Type": "application/json"
};

return msg;
```

**响应处理：**
```javascript
// 处理重置AI配置响应
const response = msg.payload;

if (response.success) {
    const currentConfig = response.data.current_config;
    
    node.status({fill:"yellow", shape:"dot", text:"AI配置已重置"});
    
    msg.resetSuccess = true;
    msg.currentConfig = currentConfig;  // 重置后的配置（使用默认值）
} else {
    node.status({fill:"red", shape:"dot", text:"重置AI配置失败"});
    msg.resetSuccess = false;
    msg.error = response.message;
}

return msg;
```

## 错误处理

**通用错误处理Function节点：**
```javascript
// 通用API错误处理
const response = msg.payload;

if (msg.statusCode !== 200) {
    node.status({fill:"red", shape:"dot", text:`HTTP错误: ${msg.statusCode}`});
    msg.error = `HTTP请求失败: ${msg.statusCode}`;
    msg.success = false;
    return msg;
}

if (!response.success) {
    node.status({fill:"red", shape:"dot", text:`API错误: ${response.message}`});
    msg.error = response.message;
    msg.success = false;
    return msg;
}

// 成功处理
node.status({fill:"green", shape:"dot", text:"请求成功"});
msg.success = true;
msg.data = response.data;

return msg;
```

## 使用建议

1. **全局变量设置**：建议在Node-RED启动时就设置好API_URL等全局变量
2. **错误处理**：每个HTTP request节点后都应该添加错误处理逻辑
3. **状态显示**：使用node.status()来显示当前处理状态，便于调试
4. **数据保持**：在处理链中保持原始数据，避免数据丢失
5. **超时设置**：为HTTP request节点设置合适的超时时间
6. **批量处理**：对于多个图像处理任务，考虑使用延迟节点避免API过载

## 注意事项

1. 确保Flask API服务已启动并运行在指定端口
2. 图像数据必须是base64编码格式
3. API_KEY等敏感信息建议使用环境变量或加密存储
4. 大图像可能需要较长处理时间，建议设置合适的超时
5. 模板图片路径必须是Flask服务器可访问的本地路径
