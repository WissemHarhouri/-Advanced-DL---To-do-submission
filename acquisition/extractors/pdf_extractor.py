from PyPDF2 import PdfReader
from io import BytesIO
 
def extract_text_from_pdf_bytes(file_bytes):
    try:
        pdf_reader = PdfReader(BytesIO(file_bytes))
        return "".join([page.extract_text() or "" for page in pdf_reader.pages])
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return None