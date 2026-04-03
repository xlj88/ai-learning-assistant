import re
from app.services.knowledge_service import search_knowledge

def extract_keywords(text: str, max_keywords: int = 5):
    stop_words = {'的', '和', '与', '或', '是', '在', '有', '为', '了', '到', '中', '对', '将', '可以', '需要', '进行', '学习', '掌握', '了解', '通过', '使用', '方法', '内容', '知识', '技能', '任务', '目标', '完成', '练习', '复习'}
    
    words = re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', text)
    
    keywords = []
    for word in words:
        if len(word) >= 2 and word not in stop_words:
            keywords.append(word)
    
    unique_keywords = []
    seen = set()
    for kw in keywords:
        if kw not in seen:
            seen.add(kw)
            unique_keywords.append(kw)
    
    return unique_keywords[:max_keywords]

def get_recommended_knowledge(task_title: str, task_description: str, limit: int = 3):
    title_keywords = extract_keywords(task_title, 3)
    desc_keywords = extract_keywords(task_description, 5)
    
    all_keywords = title_keywords + desc_keywords
    unique_keywords = list(dict.fromkeys(all_keywords))
    
    recommendations = []
    seen_content = set()
    
    for keyword in unique_keywords:
        results = search_knowledge(keyword, limit=2)
        for result in results:
            content_preview = result['content'][:100]
            if content_preview not in seen_content:
                seen_content.add(content_preview)
                recommendations.append({
                    'keyword': keyword,
                    'content': result['content'],
                    'score': result['score'],
                    'metadata': result['metadata']
                })
                
                if len(recommendations) >= limit:
                    return recommendations
    
    return recommendations

def get_plan_recommendations(tasks: list):
    all_recommendations = {}
    
    for task in tasks:
        task_id = task.get('task_id', '')
        title = task.get('title', '')
        description = task.get('description', '')
        
        recommendations = get_recommended_knowledge(title, description)
        if recommendations:
            all_recommendations[task_id] = recommendations
    
    return all_recommendations
