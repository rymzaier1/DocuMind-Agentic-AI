from src.loader import load_documents
from src.preprocessing import preprocess_documents
from src.chunking import create_chunks


def test_chunking():
    # 1. Chargement des PDF
    documents = load_documents()

    # 2. Prétraitement
    processed_documents = preprocess_documents(documents)

    # 3. Découpage en chunks
    chunks = create_chunks(
        processed_documents,
        chunk_size=1000,
        chunk_overlap=150
    )

    # 4. Affichage de deux chunks
    print("\n========== RESULTAT DU TEST ==========")

    for chunk in chunks[:2]:
        print("\nID :", chunk["id"])
        print("Source :", chunk["source"])
        print("Page :", chunk["page"])
        print("Index :", chunk["chunk_index"])
        print("Contenu :")
        print(chunk["text"][:500])

    print("\nNombre total de chunks :", len(chunks))
    print("\n========== FIN DU TEST ==========")


if __name__ == "__main__":
    test_chunking()