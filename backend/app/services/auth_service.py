import os
import jwt
import hashlib
from datetime import datetime, timedelta
from app.models.user import UserCreate, User
import uuid

# 简单的内存存储，实际项目中应使用数据库
users = {}

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hashlib.sha256(plain_password.encode()).hexdigest() == hashed_password

def get_password_hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_user_by_email(email: str):
    for user in users.values():
        if user.email == email:
            return user
    return None

def create_user(user_create: UserCreate):
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user_create.password)
    user = User(
        id=user_id,
        username=user_create.username,
        email=user_create.email,
        created_at=datetime.utcnow()
    )
    users[user_id] = user
    return user
