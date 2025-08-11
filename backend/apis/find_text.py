"""
文字查找API
"""

from flask import Blueprint, request
import easyocr
from .utils import create_response, base64_to_image, validate_required_params

find_text_bp = Blueprint('find_text', __name__)

# 初始化EasyOCR读取器
reader = easyocr.Reader(['ch_sim', 'en'])

@find_text_bp.route('/api/find-text', methods=['POST'])
def find_text():
    """
    查找文字API
    传入base64图像和需要查找的文字，返回找到的坐标和是否找到
    """
    try:
        data = request.get_json()
        
        # 验证必需参数
        is_valid, error_msg = validate_required_params(data, ['image', 'text'])
        if not is_valid:
            return create_response(False, error_msg)
        
        # 转换base64为图像
        image = base64_to_image(data['image'])
        search_text = data['text']
        
        # 使用EasyOCR进行文字识别
        results = reader.readtext(image)
        
        found = False
        coordinates = None
        
        # 查找指定文字
        for (bbox, text, confidence) in results:
            if search_text in text:
                # 计算边界框中心点坐标
                x_coords = [point[0] for point in bbox]
                y_coords = [point[1] for point in bbox]
                center_x = int(sum(x_coords) / len(x_coords))
                center_y = int(sum(y_coords) / len(y_coords))
                
                found = True
                coordinates = {"x": center_x, "y": center_y}
                break
        
        return create_response(
            True, 
            f"文字查找完成，{'找到' if found else '未找到'}文字: {search_text}",
            {
                "found": found,
                "coordinates": coordinates,
                "search_text": search_text
            }
        )
        
    except Exception as e:
        return create_response(False, f"文字查找失败: {str(e)}")
