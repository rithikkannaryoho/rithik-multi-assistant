import chromadb

from app.config import CHROMA_PATH, COLLECTION_NAME

_db = chromadb.PersistentClient(path=CHROMA_PATH)
collection = _db.get_or_create_collection(
    name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
)


def _all_documents():
    """{doc_id: file_name}, rebuilt from chunk metadata so it survives restarts."""
    metas = collection.get(include=["metadatas"])["metadatas"]
    return {m["doc_id"]: m["source"] for m in metas}


def next_doc_id():
    nums = [int(d[1:]) for d in _all_documents() if d[1:].isdigit()]
    return f"d{max(nums, default=0) + 1}"


def add_chunks(doc_id, file_name, chunks, vectors):
    collection.add(
        ids=[f"{doc_id}-{i}" for i in range(len(chunks))],
        documents=[text for _, text in chunks],
        embeddings=vectors,
        metadatas=[
            {"doc_id": doc_id, "source": file_name, "page": page, "chunk": i}
            for i, (page, _) in enumerate(chunks)
        ],
    )


def list_documents():
    docs = _all_documents()
    ordered = sorted(docs, key=lambda d: int(d[1:]))
    return [{"id": d, "name": docs[d]} for d in ordered]
def search(query_vector, k=4):
    """Top k chunks with file name, page and similarity score (higher = closer)."""
    count = collection.count()
    if count == 0:
        return []
    res = collection.query(query_embeddings=[query_vector], n_results=min(k, count))
    return [
        {
            "text": res["documents"][0][i],
            "source": res["metadatas"][0][i]["source"],
            "page": res["metadatas"][0][i]["page"],
            "score": round(1 - res["distances"][0][i], 3),
        }
        for i in range(len(res["documents"][0]))
    ]