
from src.loader import load_documents
from src.preprocessing import preprocess_documents
from src.chunking import create_chunks
from src.embeddings import generate_embeddings
from src.vector_store import index_documents


def test_indexing():
    documents = load_documents()
    processed_documents = preprocess_documents(documents)

    chunks = create_chunks(
        processed_documents,
        chunk_size=1000,
        chunk_overlap=150
    )

    embeddings = generate_embeddings(chunks)
    collection = index_documents(chunks, embeddings)

    print("\n========== RESULTAT FINAL ==========")
    print("Nombre de chunks :", len(chunks))
    print("Nombre de vecteurs stockés :", collection.count())
    print("Dimension des vecteurs :", embeddings.shape[1])
    print("Collection :", collection.name)
    print("\n========== FIN DU TEST ==========")


if __name__ == "__main__":
    test_indexing()

