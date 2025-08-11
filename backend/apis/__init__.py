"""
APIs模块初始化文件
"""

from .health import health_bp
from .find_text import find_text_bp
from .find_red_point import find_red_point_bp
from .ocr import ocr_bp
from .find_image import find_image_bp
from .ai_match import ai_match_bp

# 导出所有蓝图
__all__ = [
    'health_bp',
    'find_text_bp', 
    'find_red_point_bp',
    'ocr_bp',
    'find_image_bp',
    'ai_match_bp'
]
