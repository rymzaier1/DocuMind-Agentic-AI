
from src.loader import load_documents
from src.preprocessing import preprocess_documents
from src.chunking import create_chunks
from src.embeddings import generate_embeddings


def test_embeddings():
    documents = load_documents()
    processed_documents = preprocess_documents(documents)

    chunks = create_chunks(
        processed_documents,
        chunk_size=1000,
        chunk_overlap=150
    )

    embeddings = generate_embeddings(chunks)

    print("\n========== RESULTAT DU TEST ==========")
    print("Nombre de chunks :", len(chunks))
    print("Forme de la matrice :", embeddings.shape)
    print("Dimension d'un vecteur :", len(embeddings[0]))
    print("Premier vecteur (10 premières valeurs) :")
    print(embeddings[0][:10])

    print("\n========== FIN DU TEST ==========")


if __name__ == "__main__":
    test_embeddings()
