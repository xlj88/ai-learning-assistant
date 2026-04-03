import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("DEEPSEEK_API_KEY")
API_URL = "https://api.deepseek.com/v1/chat/completions"

def get_answer(question: str, context: list = None):
    if not context:
        context = []
    
    prompt = "你是一个智能学习助手，根据用户的问题提供详细准确的回答。\n"
    prompt += f"用户问题: {question}\n"
    if context:
        prompt += "相关上下文: " + "\n".join(context) + "\n"
    prompt += "请给出详细的回答:"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一个智能学习助手，帮助用户解答学习相关的问题。"},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1000,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except Exception as e:
        return f"调用DeepSeek API失败: {str(e)}"
