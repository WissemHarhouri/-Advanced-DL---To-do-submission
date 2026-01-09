# from io import BytesIO
# import numpy as np
# from PIL import Image
# import easyocr

# easyocr_reader_instance = None  # Initialisation globale

# def get_easyocr_reader():
#     global easyocr_reader_instance
#     if easyocr_reader_instance is None:
#         try:
#             easyocr_reader_instance = easyocr.Reader(['en', 'fr'], gpu=False)
#         except Exception as e:
#             print(f"Warning: Could not initialize EasyOCR reader: {e}")
#             easyocr_reader_instance = "unavailable"
#     return easyocr_reader_instance if easyocr_reader_instance != "unavailable" else None
 
# def extract_text_from_image_bytes(file_bytes):
#     reader = get_easyocr_reader()
#     if not reader:
#         print("EasyOCR reader not available for image extraction.")
#         return None
#     try:
#         image_np = np.array(Image.open(BytesIO(file_bytes)))
#         result = reader.readtext(image_np, detail=0, paragraph=True)
#         return "\n".join(result)
#     except Exception as e:
#         print(f"Error extracting text from image: {e}")
#         return None
