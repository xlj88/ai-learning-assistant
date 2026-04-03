from flask import Blueprint, request, jsonify
from app.services.document_processor import process_document

blueprint = Blueprint('documents', __name__)

@blueprint.route("/upload", methods=["POST"])
def upload_document():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files['file']
    result = process_document(file)
    return jsonify(result)
