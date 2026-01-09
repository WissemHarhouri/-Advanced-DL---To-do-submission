from docx import Document
from io import BytesIO
 
def extract_text_from_docx_bytes(file_bytes):
    try:
        doc = Document(BytesIO(file_bytes))
        return "\n".join([paragraph.text for paragraph in doc.paragraphs])
    except Exception as e:
        print(f"Error extracting DOCX: {e}")
        return None