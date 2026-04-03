import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("DEEPSEEK_API_KEY")
API_URL = "https://api.deepseek.com/v1/chat/completions"

def generate_learning_plan(course: str, start_date: str, end_date: str, user_profile: dict = None):
    prompt = f"请为课程 '{course}' 生成一个详细的学习计划，从 {start_date} 开始到 {end_date} 结束。\n"
    prompt += "学习计划应该包括：\n"
    prompt += "1. 总体学习目标\n"
    prompt += "2. 每周学习计划（包括具体的学习内容、时间安排）\n"
    prompt += "3. 重要的学习节点和里程碑\n"
    prompt += "4. 推荐的学习资源和方法\n"
    prompt += "5. 评估方式和标准\n"
    
    if user_profile:
        prompt += "\n\n个性化要求：\n"
        
        if user_profile.get('current_level'):
            level = user_profile['current_level']
            if level == '初学者':
                prompt += "- 用户是初学者，请从基础概念开始讲解，使用通俗易懂的语言\n"
            elif level == '中级':
                prompt += "- 用户有一定基础，可以适当深入讲解，但仍需注重基础巩固\n"
            elif level == '高级':
                prompt += "- 用户是高级学习者，请深入讲解高级概念，可以跳过基础内容\n"
        
        if user_profile.get('daily_study_time'):
            time = user_profile['daily_study_time']
            prompt += f"- 用户每天可学习{time}分钟，请合理安排每日任务量\n"
        
        if user_profile.get('study_goal'):
            goal = user_profile['study_goal']
            if goal == '考试':
                prompt += "- 用户的目标是通过考试，请重点关注考试要点、常见题型和应试技巧\n"
            elif goal == '技能掌握':
                prompt += "- 用户的目标是掌握技能，请增加实践项目和案例分析\n"
            elif goal == '兴趣了解':
                prompt += "- 用户的目标是了解概念，请注重概念解释和趣味性\n"
        
        if user_profile.get('available_days'):
            days = user_profile['available_days']
            prompt += f"- 用户的学习天数：{', '.join(days)}，请根据这些天数安排学习任务\n"
        
        if user_profile.get('learning_style'):
            style = user_profile['learning_style']
            if style == '视频':
                prompt += "- 用户偏好视频学习，请推荐优质的视频学习资源\n"
            elif style == '阅读':
                prompt += "- 用户偏好阅读学习，请推荐优质的文档和书籍资源\n"
            elif style == '实践':
                prompt += "- 用户偏好动手实践，请增加实践任务和项目练习\n"
            elif style == '混合':
                prompt += "- 用户偏好混合学习方式，请综合推荐各类学习资源\n"
        
        if user_profile.get('background_knowledge'):
            background = user_profile['background_knowledge']
            prompt += f"- 用户的相关背景知识：{background}\n"
        
        if user_profile.get('weak_areas'):
            weak = user_profile['weak_areas']
            prompt += f"- 用户的薄弱领域：{', '.join(weak)}，请重点关注这些内容\n"
        
        if user_profile.get('strong_areas'):
            strong = user_profile['strong_areas']
            prompt += f"- 用户擅长的领域：{', '.join(strong)}，可以适当加快这些内容的进度\n"
    
    prompt += "\n请提供详细、实用、个性化的学习计划。"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一个专业的学习规划师，能够根据课程内容、时间安排和用户个人情况生成详细、个性化的学习计划。"},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 2000,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except Exception as e:
        return f"调用DeepSeek API失败: {str(e)}"
