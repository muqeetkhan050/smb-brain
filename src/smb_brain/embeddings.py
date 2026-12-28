import voyageai

from smb_brain.config import settings

MODEL = "voyage-4"

client = voyageai.Client(api_key=settings.voyage_api_key)


def embed_documents(texts: list[str]) -> list[list[float]]:
    """Embed chunks of documents for storage. Returns one vector per text."""
    result = client.embed(texts, model=MODEL, input_type="document")
    return result.embeddings


def embed_query(text: str) -> list[float]:
    """Embed a user's question for searching."""
    result = client.embed([text], model=MODEL, input_type="query")
    return result.embeddings[0]

