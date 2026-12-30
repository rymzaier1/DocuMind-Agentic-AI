
import chromadb
from pathlib import Path

DATABASE_PATH = "database/chroma_db"
COLLECTION_NAME = "documind_collection"


def create_vector_store():
    Path(DATABASE_PATH).mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(path=DATABASE_PATH)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return collection


def index_documents(chunks, embeddings):
    if len(chunks) != len(embeddings):
        raise ValueError("Le nombre de chunks et de vecteurs est différent.")

    collection = create_vector_store()

    ids = [chunk["id"] for chunk in chunks]
    documents = [chunk["text"] for chunk in chunks]

    metadatas = [
        {
            "source": chunk["source"],
            "page": int(chunk["page"]),
            "chunk_index": int(chunk["chunk_index"])
        }
        for chunk in chunks
    ]

    collection.upsert(
        ids=ids,
        embeddings=embeddings.tolist(),
        documents=documents,
        metadatas=metadatas
    )

    print("\n========== INDEXATION ==========")
    print("Nombre de chunks indexés :", collection.count())
    print("Métrique utilisée : cosine")

    return collection
