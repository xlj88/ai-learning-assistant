from pydantic import BaseModel
from typing import List

class LearningTask(BaseModel):
    task_id: str
    title: str
    description: str
    estimated_time: int
    day_number: int
    status: str = "pending"
    completed_at: str = ""
    actual_time: int = 0
    feedback: str = ""

class LearningPlanModel(BaseModel):
    plan_id: str
    user_id: str
    course: str
    start_date: str
    end_date: str
    tasks: List[LearningTask]
    created_at: str
    updated_at: str

class ProgressUpdate(BaseModel):
    task_id: str
    status: str
    actual_time: int = 0
    feedback: str = ""
