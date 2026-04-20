import os
import chromadb
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()

# ✅ Free local embedding model — no API key needed!
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Persistent ChromaDB stored on disk
chroma_client = chromadb.PersistentClient(path="./data/chroma_db")

COLLECTION_NAME = "codebase"
BATCH_SIZE = 50


def get_or_create_collection(reset: bool = False):
    """Get existing or create new ChromaDB collection."""
    if reset:
        try:
            chroma_client.delete_collection(COLLECTION_NAME)
            print("🗑️  Deleted old collection")
        except Exception:
            pass

    collection = chroma_client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )
    return collection


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of texts using free local sentence-transformers."""
    embeddings = embedder.encode(texts, show_progress_bar=False)
    return embeddings.tolist()


def embed_and_store(chunks: list[dict], reset: bool = True) -> chromadb.Collection:
    """Embed all chunks and store in ChromaDB."""
    collection = get_or_create_collection(reset=reset)

    total = len(chunks)
    print(f"🔢 Embedding {total} chunks...")

    for i in range(0, total, BATCH_SIZE):
        batch = chunks[i:i + BATCH_SIZE]
        texts = [c["content"] for c in batch]
        ids = [f"chunk_{i + j}" for j in range(len(batch))]
        metadatas = [
            {
                "file": c["file"],
                "name": c.get("name", "unknown"),
                "type": c.get("type", "unknown"),
                "start_line": c.get("start_line", 0),
                "end_line": c.get("end_line", 0),
                "language": c.get("language", "unknown"),
            }
            for c in batch
        ]
        embeddings = embed_texts(texts)
        collection.add(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)
        progress = min(i + BATCH_SIZE, total)
        print(f"  ✅ Embedded {progress}/{total} chunks", end="\r")

    print(f"\n🎉 All {total} chunks stored in ChromaDB!")
    return collection


def load_collection() -> chromadb.Collection:
    return chroma_client.get_collection(COLLECTION_NAME)


def get_collection_stats() -> dict:
    try:
        col = load_collection()
        return {"total_chunks": col.count(), "collection_name": COLLECTION_NAME}
    except Exception:
        return {"total_chunks": 0, "collection_name": COLLECTION_NAME}
