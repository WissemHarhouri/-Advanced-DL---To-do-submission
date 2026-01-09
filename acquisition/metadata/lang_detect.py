from langdetect import detect, LangDetectException
 
def detect_document_language(text_sample):
    try:
        return detect(text_sample) if text_sample and len(text_sample) > 10 else "unknown"
    except (LangDetectException, Exception) as e:
        print(f"Language detection error: {e}")
        return "unknown"