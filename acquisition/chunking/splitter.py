def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200):
    """
    Simple text chunking by word count with overlap.
    
    Args:
        text: Text to chunk
        chunk_size: Number of words per chunk (default: 1000)
        overlap: Number of words to overlap between chunks (default: 200)
    
    Returns:
        List of text chunks
    """
    words = text.split()
    chunks = []
    current_pos = 0
    
    while current_pos < len(words):
        end_pos = min(current_pos + chunk_size, len(words))
        chunk_words = words[current_pos:end_pos]
        chunk_text = " ".join(chunk_words)
        
        if chunk_text.strip():
            chunks.append(chunk_text)
        
        if end_pos == len(words):
            break
        
        current_pos += (chunk_size - overlap)
    
    return chunks

