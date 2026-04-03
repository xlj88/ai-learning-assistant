import uuid
import re
from datetime import datetime
from app.models.learning_progress import LearningPlanModel, LearningTask

learning_plans = {}

def parse_plan_to_tasks(plan_text: str, course: str, start_date: str, end_date: str, user_id: str = "default_user"):
    plan_id = str(uuid.uuid4())
    tasks = []
    
    lines = plan_text.split('\n')
    current_task = None
    task_number = 0
    day_number = 1
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        if re.match(r'^第[一二三四五六七八九十]+[天周]', line) or re.match(r'^Week\s*\d+', line, re.IGNORECASE):
            day_number += 1
            continue
        
        if re.match(r'^\d+[\.\、]', line) or re.match(r'^[\-\*]\s*\*\*', line):
            task_number += 1
            if current_task:
                tasks.append(current_task)
            
            title = re.sub(r'^\d+[\.\、]\s*', '', line)
            title = re.sub(r'^[\-\*]\s*\*\*|\*\*\s*$', '', title).strip()
            
            current_task = LearningTask(
                task_id=str(uuid.uuid4()),
                title=title,
                description="",
                estimated_time=30,
                day_number=day_number,
                status="pending"
            )
        elif current_task and line:
            current_task.description += line + " "
    
    if current_task:
        tasks.append(current_task)
    
    if not tasks:
        task_number += 1
        tasks.append(LearningTask(
            task_id=str(uuid.uuid4()),
            title=f"{course}学习任务",
            description=plan_text[:200],
            estimated_time=60,
            day_number=1,
            status="pending"
        ))
    
    plan = LearningPlanModel(
        plan_id=plan_id,
        user_id=user_id,
        course=course,
        start_date=start_date,
        end_date=end_date,
        tasks=tasks,
        created_at=datetime.utcnow().isoformat(),
        updated_at=datetime.utcnow().isoformat()
    )
    
    learning_plans[plan_id] = plan
    return plan

def save_plan(user_id: str, plan: LearningPlanModel):
    learning_plans[plan.plan_id] = plan
    return plan

def get_plan(plan_id: str):
    return learning_plans.get(plan_id)

def get_user_plans(user_id: str):
    return [plan for plan in learning_plans.values() if plan.user_id == user_id]

def update_task_progress(plan_id: str, task_id: str, status: str, actual_time: int = None, feedback: str = None):
    plan = learning_plans.get(plan_id)
    if not plan:
        return None
    
    for task in plan.tasks:
        if task.task_id == task_id:
            task.__dict__['status'] = status
            if status == "completed":
                task.__dict__['completed_at'] = datetime.utcnow().isoformat()
            if actual_time:
                task.__dict__['actual_time'] = actual_time
            if feedback:
                task.__dict__['feedback'] = feedback
            break
    
    learning_plans[plan_id] = plan
    return plan

def get_progress_stats(plan_id: str):
    plan = learning_plans.get(plan_id)
    if not plan:
        return None
    
    total_tasks = len(plan.tasks)
    completed_tasks = sum(1 for task in plan.tasks if task.status == "completed")
    skipped_tasks = sum(1 for task in plan.tasks if task.status == "skipped")
    pending_tasks = sum(1 for task in plan.tasks if task.status == "pending")
    
    total_estimated_time = sum(task.estimated_time for task in plan.tasks)
    total_actual_time = sum(task.actual_time for task in plan.tasks if task.actual_time)
    
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    return {
        "plan_id": plan_id,
        "course": plan.course,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "skipped_tasks": skipped_tasks,
        "pending_tasks": pending_tasks,
        "completion_rate": round(completion_rate, 2),
        "total_estimated_time": total_estimated_time,
        "total_actual_time": total_actual_time,
        "start_date": plan.start_date,
        "end_date": plan.end_date
    }
