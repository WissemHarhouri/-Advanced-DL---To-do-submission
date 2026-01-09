
import os
from dotenv import load_dotenv
import openai

EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")

def get_document_embedding(text, api_key=None, model=EMBEDDING_MODEL):
    """
    Génère l'embedding du texte complet via l'API OpenAI.
    """
    load_dotenv()
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY is missing.")
        print("  Please set OPENAI_API_KEY in your .env file")
        return None
    if not text or not text.strip():
        print("Error: No text provided for embedding.")
        return None
    try:
        openai.api_key = api_key
        text_to_embed = text.replace("\n", " ").strip()
        if not text_to_embed:
            print("Warning: Empty text after cleaning.")
            return None
        print(f"[DEBUG] Generating embedding with model: {model}")
        print(f"[DEBUG] Text length: {len(text_to_embed)} chars")
        response = openai.embeddings.create(
            input=text_to_embed,
            model=model
        )
        print(f"[DEBUG] Embedding response received")
        # OpenAI returns a list of embeddings (one per input)
        emb = response.data[0].embedding
        return emb
    except Exception as e:
        print(f"Error during OpenAI embedding: {type(e).__name__}: {e}")
        print("[ERROR] Possible causes:")
        print("  - Invalid OPENAI_API_KEY")
        print("  - Network connection issue to api.openai.com")
        print("  - Rate limiting or quota exceeded")
        print(f"  - Full error: {str(e)}")
        return None
