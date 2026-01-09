from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
import os

qdrant_host = os.getenv("QDRANT_HOST")
qdrant_port = int(os.getenv("QDRANT_PORT", 6333))

client = QdrantClient(host=qdrant_host, port=qdrant_port)

collections = client.get_collections()
collection_names = [col.name for col in collections.collections]

if "Chunk" in collection_names:
    print("Collection Chunk already exists")
else:
    print("Creating collection Chunk...")
    client.create_collection(
        collection_name="Chunk",
        vectors_config=VectorParams(
            size=1536,
            distance=Distance.COSINE,
        ),
    )
    print("Collection Chunk created successfully")
