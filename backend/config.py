# Flask 应用配置文件

import os

class Config:
    """基础配置"""
    # Flask基础配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    DEBUG = True
    
    # 服务器配置
    HOST = '0.0.0.0'
    PORT = 5000
    
    # EasyOCR配置
    OCR_LANGUAGES = ['ch_sim', 'en']  # 支持的语言
    
    # 图像处理配置
    MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 最大图像大小 10MB
    ALLOWED_IMAGE_FORMATS = ['PNG', 'JPEG', 'JPG', 'BMP', 'TIFF']
    
    # 红色检测HSV范围
    RED_HSV_RANGES = [
        ([0, 50, 50], [10, 255, 255]),    # 红色范围1
        ([170, 50, 50], [180, 255, 255])  # 红色范围2
    ]
    
    # 模板匹配默认阈值
    DEFAULT_MATCH_THRESHOLD = 0.8
    
    # 最小红色区域面积
    MIN_RED_AREA = 10
    
    # OpenAI配置
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY') or 'sk-your-openai-api-key-here'
    OPENAI_BASE_URL = os.environ.get('OPENAI_BASE_URL') or 'https://your-openai-base-url-here'
    OPENAI_MODEL = os.environ.get('OPENAI_MODEL') or 'qwen-plus'
    
    # 匹配回答文件路径
    REPLIES_DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'replies_data.json')

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    
class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY')

# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
