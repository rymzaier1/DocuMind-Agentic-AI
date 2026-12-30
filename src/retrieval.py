
from src.embeddings import load_embedding_model
from src.vector_store import create_vector_store


def retrieve_chunks(question, top_k=5):
    """Recherche les chunks les plus similaires à la question."""

    if not question.strip():
        raise ValueError("La question ne peut pas être vide.")

    model = load_embedding_model()

    question_embedding = model.encode(
        question,
        convert_to_numpy=True
    )

    collection = create_vector_store()

    if collection.count() == 0:
        return []

    results = collection.query(
        query_embeddings=[question_embedding.tolist()],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved_chunks = []

    for i in range(len(results["ids"][0])):
        retrieved_chunks.append({
            "id": results["ids"][0][i],
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "page": results["metadatas"][0][i]["page"],
            "distance": results["distances"][0][i]
        })

    return retrieved_chunks


def check_context_relevance(chunks, threshold=0.65):
    """Vérifie la pertinence des passages récupérés."""

    if not chunks:
        return False

    # Pour ChromaDB avec la métrique cosine :
    # distance = 1 - similarité cosinus.
    return any(
        (1 - chunk["distance"]) >= threshold
        for chunk in chunks
    )
