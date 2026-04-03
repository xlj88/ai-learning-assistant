from datetime import datetime
from typing import Dict, List
from app.services.learning_progress_service import get_plan

def calculate_learning_effectiveness(plan_id: str):
    plan = get_plan(plan_id)
    if not plan:
        return None
    
    tasks = plan.tasks
    completed_tasks = [t for t in tasks if t.status == 'completed']
    skipped_tasks = [t for t in tasks if t.status == 'skipped']
    
    total_tasks = len(tasks)
    if total_tasks == 0:
        return None
    
    completion_rate = len(completed_tasks) / total_tasks
    skip_rate = len(skipped_tasks) / total_tasks
    
    time_efficiency = 0
    time_count = 0
    for task in completed_tasks:
        if task.actual_time and task.estimated_time and task.estimated_time > 0:
            ratio = task.estimated_time / task.actual_time
            time_efficiency += min(2, max(0.5, ratio))
            time_count += 1
    
    avg_time_efficiency = time_efficiency / time_count if time_count > 0 else 1.0
    
    consistency_score = 0
    if len(completed_tasks) > 1:
        day_numbers = [t.day_number for t in completed_tasks]
        if len(day_numbers) > 1:
            gaps = [abs(day_numbers[i+1] - day_numbers[i]) for i in range(len(day_numbers)-1)]
            avg_gap = sum(gaps) / len(gaps)
            consistency_score = max(0, 1 - (avg_gap - 1) * 0.2)
        else:
            consistency_score = 0.5
    else:
        consistency_score = 0.5
    
    effectiveness_score = (
        completion_rate * 0.4 +
        (1 - skip_rate) * 0.2 +
        min(1, avg_time_efficiency) * 0.2 +
        consistency_score * 0.2
    )
    
    return {
        'effectiveness_score': round(effectiveness_score * 100, 1),
        'completion_rate': round(completion_rate * 100, 1),
        'skip_rate': round(skip_rate * 100, 1),
        'time_efficiency': round(avg_time_efficiency * 100, 1),
        'consistency_score': round(consistency_score * 100, 1),
        'total_tasks': total_tasks,
        'completed_tasks': len(completed_tasks),
        'skipped_tasks': len(skipped_tasks)
    }

def get_learning_level(score: float):
    if score >= 80:
        return '优秀', '您的学习效果非常好！保持当前的学习节奏和方法。'
    elif score >= 60:
        return '良好', '学习效果不错，但仍有提升空间。建议关注薄弱环节。'
    elif score >= 40:
        return '一般', '学习效果有待提高。建议调整学习计划和方法。'
    else:
        return '需改进', '学习效果不理想。建议重新评估学习目标和计划。'

def generate_learning_report(plan_id: str):
    effectiveness = calculate_learning_effectiveness(plan_id)
    if not effectiveness:
        return None
    
    plan = get_plan(plan_id)
    if not plan:
        return None
    
    level, advice = get_learning_level(effectiveness['effectiveness_score'])
    
    strengths = []
    improvements = []
    
    if effectiveness['completion_rate'] >= 70:
        strengths.append('任务完成率高，学习执行力强')
    elif effectiveness['completion_rate'] < 50:
        improvements.append('任务完成率较低，建议减少每日任务量或调整学习时间')
    
    if effectiveness['time_efficiency'] >= 100:
        strengths.append('学习效率高，能在预期时间内完成任务')
    elif effectiveness['time_efficiency'] < 70:
        improvements.append('学习时间超出预期，建议延长任务预估时间或提高专注度')
    
    if effectiveness['skip_rate'] < 10:
        strengths.append('很少跳过任务，学习态度认真')
    elif effectiveness['skip_rate'] > 30:
        improvements.append('跳过任务较多，建议检查任务难度是否合适')
    
    if effectiveness['consistency_score'] >= 70:
        strengths.append('学习节奏稳定，持续性好')
    elif effectiveness['consistency_score'] < 50:
        improvements.append('学习节奏不规律，建议制定固定的学习时间表')
    
    return {
        'plan_id': plan_id,
        'course': plan.course,
        'generated_at': datetime.utcnow().isoformat(),
        'effectiveness': effectiveness,
        'level': level,
        'advice': advice,
        'strengths': strengths,
        'improvements': improvements,
        'recommendations': generate_recommendations(effectiveness)
    }

def generate_recommendations(effectiveness: Dict):
    recommendations = []
    
    if effectiveness['completion_rate'] < 50:
        recommendations.append({
            'type': 'plan_adjustment',
            'priority': 'high',
            'title': '调整学习计划',
            'description': '建议减少每日学习任务，或延长学习周期'
        })
    
    if effectiveness['time_efficiency'] < 70:
        recommendations.append({
            'type': 'time_management',
            'priority': 'medium',
            'title': '优化时间管理',
            'description': '建议使用番茄工作法，提高学习专注度'
        })
    
    if effectiveness['skip_rate'] > 30:
        recommendations.append({
            'type': 'content_review',
            'priority': 'high',
            'title': '回顾跳过的内容',
            'description': '建议回顾跳过的任务，确保知识完整性'
        })
    
    if effectiveness['consistency_score'] < 50:
        recommendations.append({
            'type': 'schedule',
            'priority': 'medium',
            'title': '建立学习习惯',
            'description': '建议每天固定时间学习，培养学习习惯'
        })
    
    if not recommendations:
        recommendations.append({
            'type': 'maintain',
            'priority': 'low',
            'title': '保持当前状态',
            'description': '继续按照当前方式学习，保持良好状态'
        })
    
    return recommendations

def get_weekly_summary(plan_id: str):
    plan = get_plan(plan_id)
    if not plan:
        return None
    
    tasks = plan.tasks
    completed_this_week = [t for t in tasks if t.status == 'completed']
    
    total_time_spent = sum(t.actual_time or 0 for t in completed_this_week)
    avg_time_per_task = total_time_spent / len(completed_this_week) if completed_this_week else 0
    
    return {
        'tasks_completed': len(completed_this_week),
        'total_time_spent': total_time_spent,
        'avg_time_per_task': round(avg_time_per_task, 1),
        'most_productive_day': get_most_productive_day(completed_this_week)
    }

def get_most_productive_day(completed_tasks: List):
    if not completed_tasks:
        return None
    
    day_counts = {}
    for task in completed_tasks:
        day = task.day_number
        day_counts[day] = day_counts.get(day, 0) + 1
    
    if not day_counts:
        return None
    
    most_productive = max(day_counts.items(), key=lambda x: x[1])
    return {
        'day': most_productive[0],
        'tasks_completed': most_productive[1]
    }
