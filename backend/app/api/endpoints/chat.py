from flask import Blueprint, request, jsonify
from app.services.chat_service import get_answer

blueprint = Blueprint('chat', __name__)

@blueprint.route("/ask", methods=["POST"])
def ask_question():
    data = request.json
    if not data or "question" not in data:
        return jsonify({"error": "Question is required"}), 400
    question = data.get("question")
    context = data.get("context", [])
    answer = get_answer(question, context)
    return jsonify({"answer": answer})
