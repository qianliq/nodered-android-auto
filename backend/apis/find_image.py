"""
图像匹配API
"""

from flask import Blueprint, request
import cv2
import numpy as np
import os
from .utils import create_response, base64_to_image, validate_required_params

find_image_bp = Blueprint('find_image', __name__)

@find_image_bp.route('/api/find-image', methods=['POST'])
def find_image():
    """
    找图片API
    使用OpenCV模板匹配，传入base64图像和模板图片路径，返回是否找到和坐标
    """
    try:
        data = request.get_json()
        
        # 验证必需参数
        is_valid, error_msg = validate_required_params(data, ['image', 'template_path'])
        if not is_valid:
            return create_response(False, error_msg)
        
        # 转换base64为图像
        image = base64_to_image(data['image'])
        template_path = data['template_path']
        
        # 检查模板图片是否存在
        if not os.path.exists(template_path):
            return create_response(False, f"模板图片不存在: {template_path}")
        
        # 读取模板图片
        template = cv2.imread(template_path)
        if template is None:
            return create_response(False, f"无法读取模板图片: {template_path}")
        
        # 转换为灰度图
        gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray_template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
        
        # 模板匹配
        result = cv2.matchTemplate(gray_image, gray_template, cv2.TM_CCOEFF_NORMED)
        
        # 设置匹配阈值
        threshold = data.get('threshold', 0.8)
        locations = np.where(result >= threshold)
        
        found = False
        coordinates = None
        match_value = 0
        
        if len(locations[0]) > 0:
            # 找到最佳匹配位置
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            # 计算中心点坐标
            h, w = gray_template.shape
            center_x = max_loc[0] + w // 2
            center_y = max_loc[1] + h // 2
            
            found = True
            coordinates = {"x": int(center_x), "y": int(center_y)}
            match_value = float(max_val)
        
        return create_response(
            True,
            f"图像匹配完成，{'找到' if found else '未找到'}匹配的图像",
            {
                "found": found,
                "coordinates": coordinates,
                "match_value": match_value,
                "threshold": threshold,
                "template_path": template_path
            }
        )
        
    except Exception as e:
        return create_response(False, f"图像匹配失败: {str(e)}")
