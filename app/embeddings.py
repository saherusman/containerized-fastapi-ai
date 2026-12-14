from fastembed import TextEmbedding

from app.config import settings

model = TextEmbedding(model_name=settings.EMBEDDING_MODEL)


def generate_embedding(text: str) -> list[float]:
    embeddings = list(model.embed([text]))
    return embeddings[0].tolist()
