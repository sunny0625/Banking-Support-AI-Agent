from openai import AsyncOpenAI
from pinecone import Pinecone
from config.settings import settings

oai = AsyncOpenAI(api_key=settings.openai_api_key)
pc = Pinecone(api_key=settings.pinecone_api_key) if settings.pinecone_api_key else None
_index = None

def get_index():
    global _index
    if _index is None and pc:
        _index = pc.Index(settings.pinecone_index_name)
    return _index

async def retrieve_banking_context(masked_query: str, top_k: int = 3) -> list[dict]:
    """Retrieve relevant banking FAQ chunks. Query must be PII-masked."""
    index = get_index()
    if not index:
        return []

    emb = await oai.embeddings.create(
        input=masked_query, model="text-embedding-3-small"
    )
    vec = emb.data[0].embedding

    results = index.query(vector=vec, top_k=top_k, include_metadata=True)
    return [{"text": m["metadata"]["text"], "score": round(m["score"], 3)}
            for m in results["matches"]]