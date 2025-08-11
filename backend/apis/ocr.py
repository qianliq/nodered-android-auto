"""
OCR识别API
"""

from flask import Blueprint, request
import easyocr
from .utils import create_response, base64_to_image, validate_required_params

ocr_bp = Blueprint('ocr', __name__)

# 初始化EasyOCR读取器
reader = easyocr.Reader(['ch_sim', 'en'])

@ocr_bp.route('/api/ocr', methods=['POST'])
def ocr_text():
    """
    OCR API
    使用EasyOCR对传入的base64图像进行OCR，返回所有内容和对应的坐标
    """
    try:
        data = request.get_json()
        
        # 验证必需参数
        is_valid, error_msg = validate_required_params(data, ['image'])
        if not is_valid:
            return create_response(False, error_msg)
        
        # 转换base64为图像
        image = base64_to_image(data['image'])
        
        # 使用EasyOCR进行文字识别
        results = reader.readtext(image)
        
        # 整理识别结果
        ocr_results = []
        for (bbox, text, confidence) in results:
            # 计算边界框坐标
            x_coords = [point[0] for point in bbox]
            y_coords = [point[1] for point in bbox]
            
            ocr_results.append({
                "text": text,
                "confidence": float(confidence),
                "bbox": {
                    "x1": int(min(x_coords)),
                    "y1": int(min(y_coords)),
                    "x2": int(max(x_coords)),
                    "y2": int(max(y_coords))
                },
                "center": {
                    "x": int(sum(x_coords) / len(x_coords)),
                    "y": int(sum(y_coords) / len(y_coords))
                }
            })
        
        return create_response(
            True,
            f"OCR识别完成，识别到{len(ocr_results)}个文本区域",
            {
                "results": ocr_results,
                "total_count": len(ocr_results)
            }
        )
        
    except Exception as e:
        return create_response(False, f"OCR识别失败: {str(e)}")
