"""
Flask 图像处理 API 主应用文件
重构版本 - 使用蓝图模式管理各个API
"""

from flask import Flask
from flask_cors import CORS
from config import Config
from apis import (
    health_bp,
    find_text_bp,
    find_red_point_bp,
    ocr_bp,
    find_image_bp,
    ai_match_bp
)

def create_app(config_class=Config):
    """应用工厂函数"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # 启用CORS
    CORS(app)
    
    # 注册蓝图
    app.register_blueprint(health_bp)
    app.register_blueprint(find_text_bp)
    app.register_blueprint(find_red_point_bp)
    app.register_blueprint(ocr_bp)
    app.register_blueprint(find_image_bp)
    app.register_blueprint(ai_match_bp)
    
    return app

# 创建应用实例
app = create_app()

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Flask 图像处理 API 服务启动中...")
    print("=" * 60)
    print(f"📍 服务地址: http://{Config.HOST}:{Config.PORT}")
    print("📋 可用接口:")
    print("   ├── GET  /api/health              - 健康检查")
    print("   ├── POST /api/find-text           - 查找文字")
    print("   ├── POST /api/find-red-point      - 查找红色点")
    print("   ├── POST /api/ocr                 - OCR识别")
    print("   ├── POST /api/find-image          - 图像匹配")
    print("   ├── POST /api/ai-match            - AI智能回答匹配")
    print("   ├── GET  /api/ai-match/replies    - 获取回答数据")
    print("   └── POST /api/ai-match/replies    - 更新回答数据")
    print("=" * 60)
    
    app.run(
        debug=Config.DEBUG,
        host=Config.HOST,
        port=Config.PORT
    )
