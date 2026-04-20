import os
from dotenv import load_dotenv
from src.ingestion.embed_store import load_collection, embedder

load_dotenv()


def retrieve(query: str, top_k: int = 6) -> list[dict]:
    """Retrieve top-k most relevant code chunks for a query."""
    collection = load_collection()

    # Embed the query using free local model
    query_embedding = embedder.encode([query])[0].tolist()

    # Query ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    retrieved = []
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]

    for doc, meta, dist in zip(docs, metas, distances):
        retrieved.append({
            "content": doc,
            "file": meta.get("file", "unknown"),
            "name": meta.get("name", "unknown"),
            "type": meta.get("type", "unknown"),
            "start_line": meta.get("start_line", 0),
            "end_line": meta.get("end_line", 0),
            "language": meta.get("language", "unknown"),
            "relevance_score": round(1 - dist, 3),
        })

    return retrieved


def format_context(chunks: list[dict]) -> str:
    """Format retrieved chunks into a clean context string for the LLM."""
    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(
            f"--- Chunk {i} ---\n"
            f"File: {chunk['file']} (lines {chunk['start_line']}-{chunk['end_line']})\n"
            f"Language: {chunk['language']} | Type: {chunk['type']} | Name: {chunk['name']}\n"
            f"Relevance: {chunk['relevance_score']}\n\n"
            f"{chunk['content']}\n"
        )
    return "\n".join(parts)
