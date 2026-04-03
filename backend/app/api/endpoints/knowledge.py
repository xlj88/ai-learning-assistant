from flask import Blueprint, request, jsonify
from app.services.knowledge_service import add_to_knowledge_base, search_knowledge
from app.services.file_parser import parse_file
import os

blueprint = Blueprint('knowledge', __name__)

@blueprint.route("/add", methods=["POST"])
def add_knowledge():
    data = request.json
    if not data or "content" not in data:
        return jsonify({"error": "Content is required"}), 400
    content = data.get("content")
    metadata = data.get("metadata", {})
    result = add_to_knowledge_base(content, metadata)
    return jsonify(result)

@blueprint.route("/add/file", methods=["POST"])
def add_knowledge_from_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    if not file.filename:
        return jsonify({"error": "No file selected"}), 400
    
    _, ext = os.path.splitext(file.filename.lower())
    supported_extensions = ['.docx', '.doc', '.pdf', '.pptx']
    
    if ext not in supported_extensions:
        return jsonify({
            "error": f"不支持的文件类型: {ext}。目前支持: .docx, .doc, .pdf, .pptx"
        }), 400
    
    import io
    file_content = file.read()
    file_stream = io.BytesIO(file_content)
    
    text = parse_file(file_stream, file.filename)
    
    if text.startswith("解析") or text.startswith("不支持"):
        return jsonify({"error": text}), 500
    
    result = add_to_knowledge_base(text, {}, file.filename)
    return jsonify(result)

@blueprint.route("/search", methods=["POST"])
def search_knowledge_base():
    data = request.json
    if not data or "query" not in data:
        return jsonify({"error": "Query is required"}), 400
    query = data.get("query")
    limit = data.get("limit", 5)
    results = search_knowledge(query, limit)
    return jsonify({"results": results})
