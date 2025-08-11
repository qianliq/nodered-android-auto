# 📊 Node-RED流程详细说明

## 🏗️ 流程架构概览

本项目包含4个主要的Node-RED流程，每个流程都有独立的功能：

1. **01-init-globals.json** - 全局变量初始化
2. **02-health-check.json** - 健康检查
3. **03-image-process.json** - 图像处理（独立）
4. **04-ai-chat.json** - AI智能聊天

## 📋 流程1: 全局变量初始化

### 目的
设置所有流程需要的全局变量，确保API服务地址正确配置。

### 主要组件
- **Inject节点**: 触发初始化
- **Function节点**: 设置全局变量
- **Debug节点**: 显示初始化结果

### 配置项
```javascript
global.set("API_URL", "http://localhost:5000");
global.set("CONFIG_LOADED", true);
```

### 使用方法
1. 点击Inject节点的按钮
2. 查看Debug输出确认配置成功
3. 所有其他流程将使用这些全局变量

---

## 🩺 流程2: 健康检查

### 目的
验证Flask API服务是否正常运行，确保所有接口可访问。

### 主要组件
- **Inject节点**: 触发健康检查
- **Function节点**: 准备健康检查请求
- **HTTP Request节点**: 发送健康检查请求
- **Function节点**: 处理响应
- **Debug节点**: 显示服务状态

### API调用
```http
GET http://localhost:5000/health
```

### 响应格式
```json
{
    "success": true,
    "message": "服务正常运行",
    "data": {
        "service": "Flask Image Processing API",
        "version": "1.0.0",
        "status": "running"
    }
}
```

### 使用方法
1. 确保Flask服务已启动
2. 点击Inject节点触发检查
3. 查看Debug输出确认服务状态

---

## 🖼️ 流程3: 图像处理（独立）

### 目的
提供四个独立的图像处理功能，每个功能都可以单独使用。

### 子流程说明

#### 3.1 OCR文字识别
**功能**: 识别图像中的所有文字内容

**输入要求**:
```javascript
msg.image = "base64_encoded_image_data";
```

**输出结果**:
```javascript
msg.ocrResults = [
    {
        text: "识别的文字",
        confidence: 0.95,
        center: [x, y],
        bbox: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
    }
];
msg.totalTextCount = 5;
```

#### 3.2 查找文字
**功能**: 在图像中查找指定文字的位置

**输入要求**:
```javascript
msg.image = "base64_encoded_image_data";
msg.searchText = "登录";
```

**输出结果**:
```javascript
msg.found = true/false;
msg.coordinates = {x: 100, y: 200}; // 如果找到
```

#### 3.3 查找红色点
**功能**: 在指定区域内查找红色点

**输入要求**:
```javascript
msg.image = "base64_encoded_image_data";
msg.region = {
    left: 25, right: 75,
    top: 25, bottom: 75
};
```

**输出结果**:
```javascript
msg.found = true/false;
msg.coordinates = {x: 150, y: 250}; // 如果找到
```

#### 3.4 图像匹配
**功能**: 在图像中查找模板图片的位置

**输入要求**:
```javascript
msg.image = "base64_encoded_image_data";
msg.templatePath = "../workingdir/photo/template.png";
msg.threshold = 0.8;
```

**输出结果**:
```javascript
msg.found = true/false;
msg.coordinates = {x: 200, y: 300}; // 如果找到
msg.matchValue = 0.85; // 匹配度
```

### 使用方法
1. 选择需要的功能，点击对应的Inject节点
2. 在Inject节点中设置必要的输入参数
3. 查看Debug输出获取处理结果
4. 每个功能都是独立的，可以单独使用

---

## 🤖 流程4: AI智能聊天

### 目的
提供智能回复匹配服务，可以根据输入找到最佳回复。

### 主要组件
- **Inject节点**: 输入用户消息
- **Function节点**: 准备AI请求
- **HTTP Request节点**: 调用AI匹配API
- **Function节点**: 处理AI响应
- **Debug节点**: 显示匹配结果

### 子功能说明

#### 4.1 AI智能匹配
**功能**: 根据用户消息找到最佳回复

**输入要求**:
```javascript
msg.userMessage = "你好";
```

**API调用**:
```http
POST http://localhost:5000/ai-match
{
    "user_message": "你好"
}
```

**输出结果**:
```javascript
msg.bestReply = "您好！有什么可以帮助您的吗？";
msg.confidence = 0.95;
msg.allReplies = [...]; // 所有候选回复
```

#### 4.2 AI配置管理
**功能**: 动态设置AI服务的配置参数

**输入要求**:
```javascript
msg.apiKey = "your_api_key";
msg.baseUrl = "https://dashscope.aliyuncs.com/compatible-mode/v1";
msg.model = "qwen-plus";
```

**API调用**:
```http
POST http://localhost:5000/ai-match/config
{
    "api_key": "your_api_key",
    "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "model": "qwen-plus"
}
```

#### 4.3 回答数据管理
**功能**: 更新AI回复数据库

**新的编辑方式**:
1. **回答数据编辑器**: 使用Template节点，可以直接在节点界面编辑JSON格式的回答数据
2. **格式验证**: 自动验证数据格式，确保每个回答项包含必要字段
3. **批量更新**: 一次性更新所有回答数据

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
    }
]
```

**使用方法**:
1. 双击"回答数据编辑器"节点
2. 在Template编辑器中修改JSON数据
3. 点击"更新回答数据"按钮触发更新
4. 查看Debug输出确认更新结果

### 使用方法
1. **AI智能匹配**: 在Inject节点中设置用户消息，点击触发匹配
2. **配置AI服务**: 在配置节点中设置API密钥和服务地址
3. **更新回答数据**: 使用Template节点编辑回答数据，然后触发更新
4. **测试功能**: 查看Debug输出获取处理结果

---

## 🔧 流程导入和使用

### 导入流程
1. 打开Node-RED编辑器
2. 点击右上角菜单 → Import
3. 选择对应的JSON文件
4. 点击Import导入流程

### 首次使用步骤
1. **导入所有流程**: 按顺序导入4个JSON文件
2. **初始化全局变量**: 运行流程1设置API地址
3. **检查服务状态**: 运行流程2确认Flask服务正常
4. **测试图像处理**: 运行流程3测试各个功能
5. **测试AI聊天**: 运行流程4测试智能回复

### 注意事项
- 确保Flask服务在http://localhost:5000运行
- 图像数据必须是base64编码格式
- 模板图片路径相对于Flask应用目录
- AI功能需要配置OpenAI API密钥

---

## 🛠️ 自定义配置

### 修改API地址
在流程1的Function节点中修改：
```javascript
global.set("API_URL", "http://your-server:port");
```

### 调整图像处理参数
在各个Inject节点中修改：
```javascript
// OCR - 无需额外参数
// 查找文字
msg.searchText = "你的文字";
// 查找红色点
msg.region = {left: 0, right: 50, top: 0, bottom: 50};
// 图像匹配
msg.threshold = 0.9; // 提高匹配精度
```

### 添加错误处理
在Function节点中添加：
```javascript
if (!response.success) {
    node.error(`API调用失败: ${response.message}`);
    return null;
}
```

---

## 📈 性能优化建议

1. **图像大小**: 建议压缩图像到合适尺寸以提高处理速度
2. **批量处理**: 对于多个图像，建议使用队列处理
3. **缓存结果**: 对于重复的模板匹配，可以缓存结果
4. **异步处理**: 使用Node-RED的异步特性处理大量请求
5. **错误重试**: 添加网络错误的重试机制

---

## 🔍 故障排除

### 常见问题

**问题1**: 无法连接到API服务
- 检查Flask服务是否启动
- 确认API地址配置正确
- 检查防火墙设置

**问题2**: 图像处理失败
- 检查图像是否正确编码为base64
- 确认图像格式支持（jpg, png, bmp）
- 检查图像文件大小

**问题3**: OCR识别不准确
- 提高图像清晰度
- 确保文字对比度足够
- 尝试不同的图像预处理

**问题4**: 模板匹配失败
- 检查模板图片路径
- 调整匹配阈值
- 确保模板图片清晰

### 调试方法
1. 开启所有Debug节点
2. 检查HTTP请求和响应
3. 查看Flask服务日志
4. 使用Postman测试API
5. 逐步测试每个功能组件
