"""
红色点查找API
"""

from flask import Blueprint, request
import cv2
import numpy as np
from .utils import create_response, base64_to_image, validate_required_params

find_red_point_bp = Blueprint('find_red_point', __name__)

@find_red_point_bp.route('/api/find-red-point', methods=['POST'])
def find_red_point():
    """
    找红色点API
    传入base64图像和搜索区域，返回是否找到红色点和坐标
    """
    try:
        data = request.get_json()
        
        # 验证必需参数
        is_valid, error_msg = validate_required_params(data, ['image'])
        if not is_valid:
            return create_response(False, error_msg)
        
        # 转换base64为图像
        image = base64_to_image(data['image'])
        height, width = image.shape[:2]
        
        # 获取搜索区域（百分比），默认全图
        region = data.get('region', {"left": 0, "right": 100, "top": 0, "bottom": 100})
        
        # 计算实际像素坐标
        left = int(width * region['left'] / 100)
        right = int(width * region['right'] / 100)
        top = int(height * region['top'] / 100)
        bottom = int(height * region['bottom'] / 100)
        
        # 裁剪搜索区域
        roi = image[top:bottom, left:right]
        
        # 转换到HSV颜色空间
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        # 定义红色范围（HSV）
        lower_red1 = np.array([0, 50, 50])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 50, 50])
        upper_red2 = np.array([180, 255, 255])
        
        # 创建红色掩码
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = cv2.bitwise_or(mask1, mask2)
        
        # 查找轮廓
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        found = False
        coordinates = None
        
        if contours:
            # 过滤有效轮廓（面积大于阈值）
            valid_contours = [c for c in contours if cv2.contourArea(c) > 10]
            
            if valid_contours:
                # 计算所有有效轮廓的质心，并按Y坐标从上到下排序
                contour_centers = []
                for contour in valid_contours:
                    M = cv2.moments(contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        contour_centers.append({
                            "x": cx + left,
                            "y": cy + top,
                            "area": cv2.contourArea(contour),
                            "center_y": cy
                        })
                
                if contour_centers:
                    # 按Y坐标排序，从上到下（Y值小的在前面）
                    contour_centers.sort(key=lambda c: c["center_y"])
                    
                    # 选择最上面的红色点
                    top_red_point = contour_centers[0]
                    found = True
                    coordinates = {"x": top_red_point["x"], "y": top_red_point["y"]}
        
        return create_response(
            True,
            f"红色点查找完成，{'找到' if found else '未找到'}红色点",
            {
                "found": found,
                "coordinates": coordinates,
                "search_region": region
            }
        )
        
    except Exception as e:
        return create_response(False, f"红色点查找失败: {str(e)}")
