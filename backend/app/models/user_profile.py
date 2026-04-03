from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class UserProfileBase(BaseModel):
    current_level: str = "初学者"
    daily_study_time: int = 60
    study_goal: str = "技能掌握"
    available_days: List[str] = []
    learning_style: str = "混合"
    background_knowledge: Optional[str] = ""
    weak_areas: Optional[List[str]] = []
    strong_areas: Optional[List[str]] = []

class UserProfileCreate(UserProfileBase):
    pass

class UserProfile(UserProfileBase):
    user_id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True
