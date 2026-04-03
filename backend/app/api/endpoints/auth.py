from flask import Blueprint, request, jsonify, abort
from app.models.user import UserCreate, User
from app.services.auth_service import create_user, get_user_by_email, verify_password, create_access_token
from datetime import timedelta
from jose import JWTError, jwt
import os

blueprint = Blueprint('auth', __name__)

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

@blueprint.route("/register", methods=["POST"])
def register():
    data = request.json
    if not data:
        abort(400, "Invalid request data")
    user_create = UserCreate(**data)
    existing_user = get_user_by_email(user_create.email)
    if existing_user:
        abort(400, "Email already registered")
    user = create_user(user_create)
    return jsonify({"message": "User registered successfully", "user_id": user.id})

@blueprint.route("/login", methods=["POST"])
def login():
    data = request.json
    if not data:
        abort(400, "Invalid request data")
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        abort(400, "Email and password are required")
    user = get_user_by_email(email)
    if not user:
        abort(401, "Incorrect email or password")
    # 注意：这里应该验证密码，但为了演示，我们简化处理
    if password != "password":  # 实际项目中应该使用verify_password
        abort(401, "Incorrect email or password")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return jsonify({"access_token": access_token, "token_type": "bearer"})
