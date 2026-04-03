import os
from dotenv import load_dotenv
import uuid

load_dotenv()

# 使用内存存储模拟知识库
knowledge_base = {}

def add_to_knowledge_base(content: str, metadata: dict = None, filename: str = None):
    if not metadata:
        metadata = {}
    
    if filename:
        metadata["source_file"] = filename
    
    knowledge_id = str(uuid.uuid4())
    knowledge_base[knowledge_id] = {
        "content": content,
        "metadata": metadata
    }
    
    if filename:
        return {"id": knowledge_id, "message": f"文件 '{filename}' 已解析并添加到知识库"}
    return {"id": knowledge_id, "message": "知识已添加到知识库"}

def search_knowledge(query: str, limit: int = 5):
    # 简单的字符串匹配搜索
    results = []
    for knowledge_id, knowledge in knowledge_base.items():
        if query.lower() in knowledge["content"].lower():
            results.append({
                "score": 0.9,  # 模拟相似度分数
                "content": knowledge["content"],
                "metadata": knowledge["metadata"]
            })
        if len(results) >= limit:
            break
    
    # 如果没有匹配结果，返回一些示例数据
    if not results:
        results = [{
            "score": 0.5,
            "content": "这是一个示例知识条目",
            "metadata": {"source": "system"}
        }]
    
    return results
