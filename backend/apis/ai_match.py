"""
OpenAI智能匹配回答API
"""

from flask import Blueprint, request
import json
import os
import sys
from openai import OpenAI
from .utils import create_response, validate_required_params

# 添加父目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

ai_match_bp = Blueprint('ai_match', __name__)

# 全局变量存储动态配置
_dynamic_config = {
    'api_key': None,
    'base_url': None,
    'model': None
}

def get_ai_config():
    """获取AI配置，优先使用动态配置，其次使用默认配置"""
    return {
        'api_key': _dynamic_config['api_key'] or Config.OPENAI_API_KEY,
        'base_url': _dynamic_config['base_url'] or Config.OPENAI_BASE_URL,
        'model': _dynamic_config['model'] or Config.OPENAI_MODEL
    }

def load_replies_data():
    """加载回答数据"""
    try:
        replies_file = Config.REPLIES_DATA_FILE
        
        if os.path.exists(replies_file):
            with open(replies_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # 如果文件不存在，返回默认数据
            return {
                "replies": [
                    {
                        "scene": "问候语",
                        "keywords": ["你好", "hi", "hello", "早上好", "下午好", "晚上好"],
                        "reply": "你好！很高兴为您服务。"
                    },
                    {
                        "scene": "感谢语",
                        "keywords": ["谢谢", "感谢", "thanks", "thank you"],
                        "reply": "不客气，很高兴能帮到您！"
                    },
                    {
                        "scene": "再见",
                        "keywords": ["再见", "拜拜", "bye", "goodbye", "结束"],
                        "reply": "再见！祝您生活愉快！"
                    }
                ]
            }
    except Exception as e:
        print(f"加载回答数据失败: {e}")
        return {"replies": []}

def save_replies_data(data):
    """保存回答数据"""
    try:
        replies_file = Config.REPLIES_DATA_FILE
        
        with open(replies_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存回答数据失败: {e}")
        return False

@ai_match_bp.route('/api/ai-match', methods=['POST'])
def ai_match_reply():
    """
    OpenAI智能匹配回答API
    使用OpenAI API根据对话内容匹配合适的回答
    """
    try:
        data = request.get_json()
        
        # 验证必需参数
        is_valid, error_msg = validate_required_params(data, ['context'])
        if not is_valid:
            return create_response(False, error_msg)
        
        context = data['context']
        
        # 获取AI配置（优先使用动态配置）
        config = get_ai_config()
        api_key = config['api_key']
        base_url = config['base_url']
        model = config['model']
        
        # 加载回答数据
        replies_data = load_replies_data()
        replies = replies_data.get('replies', [])
        
        if not replies:
            return create_response(False, "回答数据为空，请先配置回答数据")
        
        # 初始化OpenAI客户端
        client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        
        # 构建完整的系统提示
        system_prompt = f"""你是专门用于匹配对话内容的AI助手，你需要根据用户发送的对话内容，
在下面提供的匹配关键词中选择一个最合适的回答。

匹配规则：
1. 仔细分析用户的对话内容
2. 在匹配表中找到最符合的场景描述
3. 严格按要求原封不动地返回对应的reply内容
4. 在用户的发送内容中，有xy标记，其中偏右的是我发出的，偏左的是对方发出的内容

匹配表：
{json.dumps(replies, ensure_ascii=False, indent=2)}

注意事项：
- 你的回答内容必须是reply中的内容
- 需要原封不动地回答，不要添加任何额外内容
- 如果没有匹配项，回答'嗯嗯'
"""
        
        # 调用大模型API
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": context},
            ],
        )
        
        matched_reply = completion.choices[0].message.content
        
        return create_response(
            True,
            "AI匹配完成",
            {
                "matched_reply": matched_reply,
                "context": context,
                "model_used": model,
                "total_replies": len(replies)
            }
        )
        
    except Exception as e:
        return create_response(False, f"AI匹配失败: {str(e)}")

@ai_match_bp.route('/api/ai-match/replies', methods=['GET'])
def get_replies():
    """获取当前的回答数据"""
    try:
        replies_data = load_replies_data()
        return create_response(
            True,
            "获取回答数据成功",
            replies_data
        )
    except Exception as e:
        return create_response(False, f"获取回答数据失败: {str(e)}")

@ai_match_bp.route('/api/ai-match/replies', methods=['POST'])
def update_replies():
    """更新回答数据"""
    try:
        data = request.get_json()
        
        # 验证必需参数
        is_valid, error_msg = validate_required_params(data, ['replies'])
        if not is_valid:
            return create_response(False, error_msg)
        
        # 验证数据格式
        replies = data['replies']
        if not isinstance(replies, list):
            return create_response(False, "replies必须是数组格式")
        
        # 验证每个回答项的格式
        for i, reply in enumerate(replies):
            required_fields = ['scene', 'keywords', 'reply']
            for field in required_fields:
                if field not in reply:
                    return create_response(False, f"第{i+1}项缺少字段: {field}")
        
        # 保存数据
        if save_replies_data(data):
            return create_response(
                True,
                f"更新回答数据成功，共{len(replies)}条记录",
                data
            )
        else:
            return create_response(False, "保存回答数据失败")
            
    except Exception as e:
        return create_response(False, f"更新回答数据失败: {str(e)}")

@ai_match_bp.route('/api/ai-match/config', methods=['POST'])
def set_ai_config():
    """设置AI配置参数"""
    try:
        data = request.get_json()
        
        # 更新动态配置
        if 'api_key' in data:
            _dynamic_config['api_key'] = data['api_key']
        if 'base_url' in data:
            _dynamic_config['base_url'] = data['base_url']  
        if 'model' in data:
            _dynamic_config['model'] = data['model']
        
        # 获取当前配置用于返回
        current_config = get_ai_config()
        
        return create_response(
            True,
            "AI配置设置成功",
            {
                "current_config": {
                    "api_key": current_config['api_key'][:20] + "..." if current_config['api_key'] else None,  # 隐藏部分API密钥
                    "base_url": current_config['base_url'],
                    "model": current_config['model']
                },
                "dynamic_config_set": {
                    "api_key": _dynamic_config['api_key'] is not None,
                    "base_url": _dynamic_config['base_url'] is not None,
                    "model": _dynamic_config['model'] is not None
                }
            }
        )
        
    except Exception as e:
        return create_response(False, f"设置AI配置失败: {str(e)}")

@ai_match_bp.route('/api/ai-match/config', methods=['GET'])
def get_ai_config_info():
    """获取当前AI配置信息"""
    try:
        current_config = get_ai_config()
        
        return create_response(
            True,
            "获取AI配置成功",
            {
                "current_config": {
                    "api_key": current_config['api_key'][:20] + "..." if current_config['api_key'] else None,  # 隐藏部分API密钥
                    "base_url": current_config['base_url'],
                    "model": current_config['model']
                },
                "config_source": {
                    "api_key": "dynamic" if _dynamic_config['api_key'] else "config_file",
                    "base_url": "dynamic" if _dynamic_config['base_url'] else "config_file",
                    "model": "dynamic" if _dynamic_config['model'] else "config_file"
                },
                "dynamic_config_set": {
                    "api_key": _dynamic_config['api_key'] is not None,
                    "base_url": _dynamic_config['base_url'] is not None,
                    "model": _dynamic_config['model'] is not None
                }
            }
        )
        
    except Exception as e:
        return create_response(False, f"获取AI配置失败: {str(e)}")

@ai_match_bp.route('/api/ai-match/config', methods=['DELETE'])
def reset_ai_config():
    """重置AI配置为默认值"""
    try:
        # 清空动态配置
        _dynamic_config['api_key'] = None
        _dynamic_config['base_url'] = None
        _dynamic_config['model'] = None
        
        # 获取重置后的配置
        current_config = get_ai_config()
        
        return create_response(
            True,
            "AI配置已重置为默认值",
            {
                "current_config": {
                    "api_key": current_config['api_key'][:20] + "..." if current_config['api_key'] else None,
                    "base_url": current_config['base_url'],
                    "model": current_config['model']
                }
            }
        )
        
    except Exception as e:
        return create_response(False, f"重置AI配置失败: {str(e)}")
