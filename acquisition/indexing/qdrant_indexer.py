import os

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
COLLECTION = os.getenv("QDRANT_COLLECTION")

host = os.getenv("QDRANT_HOST")
port = int(os.getenv("QDRANT_PORT", 6333))
qdrant_client = QdrantClient(host=host, port=port)


def index_documents(collection_name, embeddings, texts, metadatas):
    # Vérifie si la collection existe déjà
    if not qdrant_client.collection_exists(collection_name=collection_name):
        print(f" Création de la collection : {collection_name}")
        try:
            qdrant_client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=len(embeddings[0]), distance=Distance.COSINE
                ),
            )
        except Exception as e:
            if "already exists" in str(e) or "Collection data already exists" in str(e):
                print(f" Collection déjà existante (conflit ignoré) : {collection_name}")
            else:
                raise
    else:
        print(f" Collection déjà existante : {collection_name} (ajout de documents)")

    # Création des points à insérer
    points = [
        PointStruct(
            id=str(qdrant_client.count(collection_name=collection_name).count + i),
            vector=vec,
            payload={"text": text, **metadatas[i]},
        )
        for i, (vec, text) in enumerate(zip(embeddings, texts))
    ]

    # Insertion (upsert) des points
    qdrant_client.upsert(collection_name=collection_name, points=points)
    print(f" {len(points)} documents ajoutés à la collection '{collection_name}'")
