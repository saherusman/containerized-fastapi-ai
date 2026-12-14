from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from app.config import settings

client = QdrantClient(url=settings.QDRANT_URL)

COLLECTION_NAME = "documents"


def create_collection() -> None:
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE,
            ),
        )
