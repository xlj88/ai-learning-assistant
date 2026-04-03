from app.services.file_parser import parse_file
import os

def process_document(file):
    _, ext = os.path.splitext(file.filename.lower())
    
    supported_extensions = ['.docx', '.doc', '.pdf', '.pptx']
    
    if ext not in supported_extensions:
        return {
            "filename": file.filename,
            "text": "",
            "message": f"不支持的文件类型: {ext}。目前支持: .docx, .pdf, .pptx"
        }
    
    text = parse_file(file.stream, file.filename)
    
    return {
        "filename": file.filename,
        "text": text,
        "message": "文档解析完成"
    }
