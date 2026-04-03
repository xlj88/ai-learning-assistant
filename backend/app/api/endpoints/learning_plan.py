from flask import Blueprint, request, jsonify
from app.services.learning_plan_service import generate_learning_plan

blueprint = Blueprint('learning_plan', __name__)

@blueprint.route("/generate", methods=["POST"])
def generate_plan():
    data = request.json
    if not data:
        return jsonify({"error": "Invalid request data"}), 400
    course = data.get("course")
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    user_profile = data.get("user_profile")
    
    if not course or not start_date or not end_date:
        return jsonify({"error": "Course, start_date, and end_date are required"}), 400
    
    plan = generate_learning_plan(course, start_date, end_date, user_profile)
    return jsonify({"plan": plan})
