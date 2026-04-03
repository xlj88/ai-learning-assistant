import uuid
from datetime import datetime
from app.models.user_profile import UserProfileCreate, UserProfile

user_profiles = {}

def create_profile(user_id: str, profile_data: dict):
    profile_id = str(uuid.uuid4())
    
    # 确保所有字段都有默认值
    available_days = profile_data.get('available_days')
    if not available_days or len(available_days) == 0:
        available_days = ['周一', '周二', '周三', '周四', '周五']
    
    profile = UserProfile(
        user_id=user_id,
        current_level=profile_data.get('current_level') or '初学者',
        daily_study_time=profile_data.get('daily_study_time') or 60,
        study_goal=profile_data.get('study_goal') or '技能掌握',
        available_days=available_days,
        learning_style=profile_data.get('learning_style') or '混合',
        background_knowledge=profile_data.get('background_knowledge') or '',
        weak_areas=profile_data.get('weak_areas') or [],
        strong_areas=profile_data.get('strong_areas') or [],
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    user_profiles[user_id] = profile
    return profile

def get_profile(user_id: str):
    return user_profiles.get(user_id)

def update_profile(user_id: str, profile_data: dict):
    if user_id not in user_profiles:
        return None

    profile = user_profiles[user_id]
    for key, value in profile_data.items():
        if key in ('created_at', 'updated_at', 'user_id'):
            continue
        if hasattr(profile, key):
            profile.__dict__[key] = value

    user_profiles[user_id] = profile
    return profile

def delete_profile(user_id: str):
    if user_id in user_profiles:
        del user_profiles[user_id]
        return True
    return False
