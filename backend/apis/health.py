"""
健康检查API
"""

from flask import Blueprint
from .utils import create_response

health_bp = Blueprint('health', __name__)

@health_bp.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return create_response(True, "服务正常运行", {"status": "healthy"})
