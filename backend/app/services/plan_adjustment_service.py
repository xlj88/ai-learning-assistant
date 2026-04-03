from datetime import datetime, timedelta
from typing import List, Dict
from app.services.learning_progress_service import get_plan, update_task_progress, learning_plans
from app.services.learning_plan_service import generate_learning_plan

def analyze_progress_pattern(plan_id: str):
    plan = get_plan(plan_id)
    if not plan:
        return None
    
    tasks = plan.tasks
    completed_tasks = [t for t in tasks if t.status == 'completed']
    skipped_tasks = [t for t in tasks if t.status == 'skipped']
    pending_tasks = [t for t in tasks if t.status == 'pending']
    
    total_tasks = len(tasks)
    completion_rate = len(completed_tasks) / total_tasks if total_tasks > 0 else 0
    skip_rate = len(skipped_tasks) / total_tasks if total_tasks > 0 else 0
    
    time_analysis = []
    for task in completed_tasks:
        if task.actual_time and task.estimated_time:
            ratio = task.actual_time / task.estimated_time if task.estimated_time > 0 else 1
            time_analysis.append({
                'task_id': task.task_id,
                'estimated': task.estimated_time,
                'actual': task.actual_time,
                'ratio': ratio
            })
    
    avg_time_ratio = sum(t['ratio'] for t in time_analysis) / len(time_analysis) if time_analysis else 1.0
    
    return {
        'total_tasks': total_tasks,
        'completed': len(completed_tasks),
        'skipped': len(skipped_tasks),
        'pending': len(pending_tasks),
        'completion_rate': completion_rate,
        'skip_rate': skip_rate,
        'avg_time_ratio': avg_time_ratio,
        'time_analysis': time_analysis
    }

def generate_adjustment_suggestions(plan_id: str):
    analysis = analyze_progress_pattern(plan_id)
    if not analysis:
        return []
    
    suggestions = []
    
    if analysis['avg_time_ratio'] > 1.3:
        suggestions.append({
            'type': 'time_adjustment',
            'priority': 'high',
            'message': f"您的实际学习时间平均比预期多{int((analysis['avg_time_ratio']-1)*100)}%，建议延长后续任务的预计时间",
            'action': 'extend_time',
            'data': {'ratio': analysis['avg_time_ratio']}
        })
    elif analysis['avg_time_ratio'] < 0.7:
        suggestions.append({
            'type': 'time_adjustment',
            'priority': 'medium',
            'message': f"您的学习效率很高，实际时间比预期少{int((1-analysis['avg_time_ratio'])*100)}%，可以增加学习内容",
            'action': 'add_content',
            'data': {'ratio': analysis['avg_time_ratio']}
        })
    
    if analysis['skip_rate'] > 0.3:
        suggestions.append({
            'type': 'content_adjustment',
            'priority': 'high',
            'message': f"您跳过了{int(analysis['skip_rate']*100)}%的任务，建议重新评估学习计划是否合适",
            'action': 'replan',
            'data': {'skip_rate': analysis['skip_rate']}
        })
    
    if analysis['completion_rate'] < 0.3 and analysis['pending'] > 5:
        suggestions.append({
            'type': 'pace_adjustment',
            'priority': 'medium',
            'message': "学习进度较慢，建议调整学习节奏或减少每日任务量",
            'action': 'slow_down',
            'data': {'completion_rate': analysis['completion_rate']}
        })
    
    return suggestions

def adjust_plan_times(plan_id: str, ratio: float = None):
    plan = get_plan(plan_id)
    if not plan:
        return None
    
    if ratio is None:
        analysis = analyze_progress_pattern(plan_id)
        if not analysis:
            return None
        ratio = analysis['avg_time_ratio']
    
    adjustment_factor = ratio if ratio > 1 else 1 / ratio if ratio < 1 else 1
    
    for task in plan.tasks:
        if task.status == 'pending':
            new_time = int(task.estimated_time * adjustment_factor)
            task.estimated_time = max(15, min(240, new_time))
    
    return plan.dict()

def get_next_day_tasks(plan_id: str, count: int = 3):
    plan = get_plan(plan_id)
    if not plan:
        return []
    
    pending_tasks = [t for t in plan.tasks if t.status == 'pending']
    
    analysis = analyze_progress_pattern(plan_id)
    if analysis and analysis['avg_time_ratio'] > 1.2:
        count = max(1, count - 1)
    
    return [t.dict() for t in pending_tasks[:count]]

def should_regenerate_plan(plan_id: str):
    analysis = analyze_progress_pattern(plan_id)
    if not analysis:
        return False, None
    
    if analysis['skip_rate'] > 0.5:
        return True, "skip_rate_too_high"
    
    if analysis['completion_rate'] < 0.2 and analysis['pending'] > 3:
        return True, "low_completion_rate"
    
    return False, None
