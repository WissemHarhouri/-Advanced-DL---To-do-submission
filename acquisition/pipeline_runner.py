import os
import uuid
from datetime import datetime
from qdrant_client.models import Distance, VectorParams, PointStruct
from .chunking.splitter import chunk_text
from .cleaning.cleaner import preprocess_text_for_rag
from .indexing.qdrant_indexer import qdrant_client  
from .metadata.lang_detect import detect_document_language
from .vectorization.encoder import EMBEDDING_MODEL, get_document_embedding

COLLECTION = os.getenv("QDRANT_COLLECTION", "Chunk")


def ensure_collection_exists(qc, collection_name):
    """Create the Qdrant collection if it doesn't exist."""
    if not qc.collection_exists(collection_name=collection_name):
        try:
            qc.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
            )
        except Exception as e:
            if "already exists" in str(e) or "Collection data already exists" in str(e):
                print(f" Collection déjà existante (conflit ignoré) : {collection_name}")
            else:
                raise


def process_and_index_document_in_memory(
    doc_text_to_process,
    doc_name_for_processing,
    source_type_for_processing,
    api_key=None,
    embedding_model_name=None,
    chunk_method=None,
    doc_counter=None,
    chunk_size_words=150,
    chunk_overlap_words=20,
    global_chunk_index=0,
    precomputed_chunks=None,
    return_upsert_result=False,
    collection_name=None,
):
    

    if not doc_text_to_process.strip():
        print(f"Warning: No text to process for '{doc_name_for_processing}'.")
        return 0, global_chunk_index

    # Use provided collection_name or fallback to global COLLECTION
    col_name = collection_name or COLLECTION
    # Make sure the collection exists before inserting
    ensure_collection_exists(qdrant_client, col_name)

    # Prepare chunks
    detected_lang = "unknown"
    if precomputed_chunks is not None:
        new_chunks_text = precomputed_chunks
        cleaned_text = doc_text_to_process
    else:
        cleaned_text = preprocess_text_for_rag(doc_text_to_process)
        try:
            detected_lang = detect_document_language(cleaned_text[:500])
        except Exception as e:
            print(f"Error detecting language: {e}")
            detected_lang = "unknown"
        new_chunks_text = []

        if chunk_method == "Sémantique (sections CV)":
            chunks = chunk_text(cleaned_text, chunk_size=chunk_size_words, overlap=chunk_overlap_words)
            new_chunks_text = [{"section": "semantic", "content": c} for c in chunks]

        elif chunk_method in ["Paragraphe (\\n\\n)", "Paragraphe"]:
            paragraphs = [p.strip() for p in cleaned_text.split("\n\n") if p.strip()]
            new_chunks_text = [{"section": "paragraph", "content": p} for p in paragraphs]

        elif chunk_method in ["Taille Fixe (Mots)", "Taille Fixe"]:
            fixed_chunks = chunk_text(
                cleaned_text, chunk_size=chunk_size_words, overlap=chunk_overlap_words
            )
            new_chunks_text = [{"section": "fixed_chunk", "content": c} for c in fixed_chunks]

        else:
            print(f"Warning: Unknown chunk method '{chunk_method}'. Defaulting to paragraph.")
            paragraphs = [p.strip() for p in cleaned_text.split("\n\n") if p.strip()]
            new_chunks_text = [{"section": "paragraph", "content": p} for p in paragraphs]

        if not new_chunks_text:
            print(f"Warning: No chunks generated for '{doc_name_for_processing}'.")
            return 0, global_chunk_index

    # Language detection if using precomputed chunks
    if precomputed_chunks is not None:
        try:
            detected_lang = (
                detect_document_language(str(new_chunks_text[0]["content"])[:500])
                if new_chunks_text else "unknown"
            )
        except Exception as e:
            print(f"Error detecting language: {e}")
            detected_lang = "unknown"

    # Index into Qdrant
    doc_id = f"doc_{doc_counter}_{str(uuid.uuid4())[:8]}"
    doc_chunk_count = 0

    for chunk in new_chunks_text:
        chunk_text = chunk["content"]
        chunk_section = chunk.get("section", "unknown")
        if not chunk_text:
            continue

        embeddings = get_document_embedding(
            chunk_text, api_key, model=embedding_model_name or EMBEDDING_MODEL
        )
        if embeddings is None:
            continue
        if not isinstance(embeddings, list) or (embeddings and not isinstance(embeddings[0], list)):
            embeddings = [embeddings]

        for sub_emb in embeddings:
            chunk_metadata_item = {
                "doc_id": doc_id,
                "doc_name": doc_name_for_processing,
                "chunk_index_in_doc": global_chunk_index,
                "source_type": source_type_for_processing,
                "char_length": len(chunk_text),
                "word_count": len(chunk_text.split()),
                "lang": detected_lang,
                "section": chunk_section,
                "created_at": datetime.now().isoformat(),
                "text": chunk_text,
            }
            qdrant_client.upsert(
                collection_name=col_name,
                points=[
                    PointStruct(
                        id=str(uuid.uuid4()),
                        vector=sub_emb,
                        payload=chunk_metadata_item,
                    )
                ],
            )
            doc_chunk_count += 1
            global_chunk_index += 1

    return doc_chunk_count, global_chunk_index
