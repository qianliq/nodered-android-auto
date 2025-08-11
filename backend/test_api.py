"""
Flask API 测试脚本
用于测试各个API接口的功能
"""

import requests
import base64
import json
import os

# API基础URL
BASE_URL = "http://localhost:5000"

def test_health():
    """测试健康检查接口"""
    print("=== 测试健康检查接口 ===")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        return result["success"]
    except Exception as e:
        print(f"错误: {e}")
        return False

def image_to_base64(image_path):
    """将图片转换为base64字符串"""
    try:
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode()
            return encoded_string
    except Exception as e:
        print(f"图片转换失败: {e}")
        return None

def test_find_text(image_path, text):
    """测试文字查找接口"""
    print(f"\n=== 测试文字查找接口 (查找: {text}) ===")
    
    base64_image = image_to_base64(image_path)
    if not base64_image:
        return False
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/find-text",
            json={
                "image": base64_image,
                "text": text
            }
        )
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        return result["success"]
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_find_red_point(image_path, region=None):
    """测试红色点查找接口"""
    print(f"\n=== 测试红色点查找接口 ===")
    
    base64_image = image_to_base64(image_path)
    if not base64_image:
        return False
    
    payload = {"image": base64_image}
    if region:
        payload["region"] = region
    
    try:
        response = requests.post(f"{BASE_URL}/api/find-red-point", json=payload)
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        return result["success"]
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_ocr(image_path):
    """测试OCR接口"""
    print(f"\n=== 测试OCR接口 ===")
    
    base64_image = image_to_base64(image_path)
    if not base64_image:
        return False
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/ocr",
            json={"image": base64_image}
        )
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        return result["success"]
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_find_image(image_path, template_path, threshold=0.8):
    """测试图像匹配接口"""
    print(f"\n=== 测试图像匹配接口 ===")
    
    base64_image = image_to_base64(image_path)
    if not base64_image:
        return False
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/find-image",
            json={
                "image": base64_image,
                "template_path": template_path,
                "threshold": threshold
            }
        )
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        return result["success"]
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_ai_match(context, api_key=None, base_url=None):
    """测试AI匹配接口"""
    print(f"\n=== 测试AI匹配接口 ===")
    
    payload = {"context": context}
    if api_key:
        payload["api_key"] = api_key
    if base_url:
        payload["base_url"] = base_url
    
    try:
        response = requests.post(f"{BASE_URL}/api/ai-match", json=payload)
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        return result["success"]
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_get_replies():
    """测试获取回答数据接口"""
    print(f"\n=== 测试获取回答数据接口 ===")
    
    try:
        response = requests.get(f"{BASE_URL}/api/ai-match/replies")
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        return result["success"]
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_update_replies():
    """测试更新回答数据接口"""
    print(f"\n=== 测试更新回答数据接口 ===")
    
    test_data = {
        "replies": [
            {
                "scene": "测试问候",
                "keywords": ["嗨", "哈喽", "你好呀"],
                "reply": "嗨！这是测试回复。"
            },
            {
                "scene": "测试感谢",
                "keywords": ["谢谢你", "感谢"],
                "reply": "不用客气！很高兴能帮到您。"
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/ai-match/replies", json=test_data)
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        return result["success"]
    except Exception as e:
        print(f"错误: {e}")
        return False

def main():
    """主测试函数"""
    print("Flask 图像处理 API 测试")
    print("=" * 50)
    
    # 测试健康检查
    if not test_health():
        print("服务未启动或不可用，请先启动API服务")
        return
    
    # 示例图片路径（需要替换为实际的图片路径）
    test_image = "../workingdir/photo/test.png"  # 需要替换为实际图片
    template_image = "../workingdir/photo/template.png"  # 需要替换为实际模板图片
    
    # 检查测试图片是否存在
    if not os.path.exists(test_image):
        print(f"\n警告: 测试图片不存在: {test_image}")
        print("请将测试图片放在指定位置，或修改test_image变量的路径")
        # 仍然测试其他不需要图片的接口
    else:
        # 运行图像相关测试
        test_find_text(test_image, "测试文字")
        test_find_red_point(test_image)
        test_find_red_point(test_image, {"left": 25, "right": 75, "top": 25, "bottom": 75})
        test_ocr(test_image)
        
        if os.path.exists(template_image):
            test_find_image(test_image, template_image)
        else:
            print(f"\n注意: 模板图片不存在: {template_image}")
            print("跳过图像匹配测试")
    
    # 测试AI相关接口
    print("\n" + "=" * 30)
    print("测试AI相关接口")
    print("=" * 30)
    
    # 测试获取回答数据
    test_get_replies()
    
    # 测试更新回答数据
    test_update_replies()
    
    # 测试AI匹配（注意：需要有效的API密钥才能正常工作）
    test_contexts = [
        "用户说：你好，有什么可以帮忙的吗？",
        "对话内容：<center>谢谢你的帮助</center>",
        "用户发送：再见，明天见！",
        "这是一个测试的对话内容"
    ]
    
    for context in test_contexts:
        test_ai_match(context)
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("\n注意事项：")
    print("1. AI匹配功能需要有效的OpenAI API密钥")
    print("2. 可以通过环境变量或在config.py中配置API密钥")
    print("3. 图像处理功能需要准备测试图片")

if __name__ == "__main__":
    main()
