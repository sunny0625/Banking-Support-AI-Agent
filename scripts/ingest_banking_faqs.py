import json
from pathlib import Path
from openai import OpenAI
from pinecone import Pinecone, ServerlessSpec
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from config.settings import settings

FAQ_DIR = Path("data/banking_faqs")
OUT_FILE = Path("data/chunks.json")

def ingest():
    # Load all .md files
    docs = []
    for f in FAQ_DIR.glob("*.md"):
        docs.extend(TextLoader(str(f)).load())
    print(f"Loaded {len(docs)} documents")

    # Chunk — smaller chunks for banking (precise answers)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=350, chunk_overlap=40,
        separators=["\n## ", "\n\n", "\n", ". "]
    )
    chunks = splitter.split_documents(docs)
    print(f"Created {len(chunks)} chunks")

    # Embed with OpenAI
    oai = OpenAI(api_key=settings.openai_api_key)
    pc = Pinecone(api_key=settings.pinecone_api_key)

    # Create index if not exists
    if settings.pinecone_index_name not in pc.list_indexes().names():
        pc.create_index(
            name=settings.pinecone_index_name,
            dimension=1536,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1")
        )
        print(f"Created index: {settings.pinecone_index_name}")

    index = pc.Index(settings.pinecone_index_name)

    # Embed and upsert in batches
    BATCH = 50
    saved = []
    for i in range(0, len(chunks), BATCH):
        batch = chunks[i:i+BATCH]
        texts = [c.page_content for c in batch]
        resp = oai.embeddings.create(input=texts, model="text-embedding-3-small")
        embeddings = [r.embedding for r in resp.data]

        vectors = [{
            "id": f"bank_chunk_{i+j}",
            "values": embeddings[j],
            "metadata": {"text": texts[j], "source": batch[j].metadata.get("source","")}
        } for j in range(len(batch))]

        index.upsert(vectors=vectors)
        saved.extend([{"id": v["id"], "text": v["metadata"]["text"]} for v in vectors])
        print(f"  Upserted {i+len(batch)}/{len(chunks)} chunks")

    json.dump(saved, open(OUT_FILE, "w"), indent=2)
    print(f"Done. {len(saved)} chunks indexed.")

if __name__ == "__main__":
    ingest()