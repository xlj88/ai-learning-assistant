import os
import tempfile
from docx import Document
from PyPDF2 import PdfReader
from pptx import Presentation

# 尝试导入 pywin32 用于处理 .doc 文件
try:
    import win32com.client
    import pythoncom
    has_pywin32 = True
except ImportError:
    has_pywin32 = False

def parse_docx(file_stream):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp:
            tmp.write(file_stream.read())
            tmp_path = tmp.name
        
        doc = Document(tmp_path)
        text_parts = []
        
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text for cell in row.cells]
                if any(row_text):
                    text_parts.append(' | '.join(row_text))
        
        os.unlink(tmp_path)
        return '\n'.join(text_parts)
    except Exception as e:
        return f"解析Word文档失败: {str(e)}"

def parse_pdf(file_stream):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            tmp.write(file_stream.read())
            tmp_path = tmp.name
        
        reader = PdfReader(tmp_path)
        text_parts = []
        
        for page in reader.pages:
            text = page.extract_text()
            if text and text.strip():
                text_parts.append(text)
        
        os.unlink(tmp_path)
        return '\n'.join(text_parts)
    except Exception as e:
        return f"解析PDF文档失败: {str(e)}"

def parse_pptx(file_stream):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pptx') as tmp:
            tmp.write(file_stream.read())
            tmp_path = tmp.name
        
        prs = Presentation(tmp_path)
        text_parts = []
        
        for slide_num, slide in enumerate(prs.slides, 1):
            slide_text = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    slide_text.append(shape.text)
            
            if slide_text:
                text_parts.append(f"[幻灯片 {slide_num}]")
                text_parts.append('\n'.join(slide_text))
        
        os.unlink(tmp_path)
        return '\n'.join(text_parts)
    except Exception as e:
        return f"解析PPT文档失败: {str(e)}"

def parse_doc(file_stream):
    if not has_pywin32:
        return "解析Word 97-2003文档失败: 缺少 pywin32 库"
    
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.doc') as tmp:
            tmp.write(file_stream.read())
            tmp_path = tmp.name
        
        # 初始化 COM 环境
        pythoncom.CoInitialize()
        
        # 使用 win32com 打开 Word 文档
        word = win32com.client.Dispatch('Word.Application')
        word.Visible = False
        doc = word.Documents.Open(tmp_path)
        
        # 提取文本
        text = doc.Range().Text
        doc.Close(False)
        word.Quit()
        
        # 释放 COM 资源
        pythoncom.CoUninitialize()
        
        os.unlink(tmp_path)
        return text
    except Exception as e:
        # 确保释放 COM 资源
        try:
            pythoncom.CoUninitialize()
        except:
            pass
        return f"解析Word 97-2003文档失败: {str(e)}"

def parse_file(file_stream, filename):
    _, ext = os.path.splitext(filename.lower())
    
    if ext == '.docx':
        return parse_docx(file_stream)
    elif ext == '.doc':
        return parse_doc(file_stream)
    elif ext == '.pdf':
        return parse_pdf(file_stream)
    elif ext == '.pptx':
        return parse_pptx(file_stream)
    else:
        return f"不支持的文件类型: {ext}。目前支持: .docx, .doc, .pdf, .pptx"
