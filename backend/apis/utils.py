"""
工具函数模块
包含各个API共用的辅助函数
"""

import base64
import cv2
import numpy as np
from PIL import Image
import io
from flask import jsonify

def base64_to_image(base64_string):
    """将base64字符串转换为OpenCV图像"""
    try:
        # 移除data:image/xxx;base64,前缀
        if base64_string.startswith('data:'):
            base64_string = base64_string.split(',')[1]
        
        # 解码base64
        image_data = base64.b64decode(base64_string)
        
        # 转换为PIL图像
        pil_image = Image.open(io.BytesIO(image_data))
        
        # 转换为OpenCV格式
        cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        
        return cv_image
    except Exception as e:
        raise ValueError(f"无法解析base64图像: {str(e)}")

def create_response(success=True, message="", data=None):
    """创建统一的API响应格式"""
    return jsonify({
        "success": success,
        "message": message,
        "data": data
    })

def validate_required_params(data, required_params):
    """验证必需参数"""
    if not data:
        return False, "请求数据为空"
    
    missing_params = []
    for param in required_params:
        if param not in data:
            missing_params.append(param)
    
    if missing_params:
        return False, f"缺少必要参数: {', '.join(missing_params)}"
    
    return True, ""
