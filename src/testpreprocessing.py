
from src.loader import load_documents
from src.preprocessing import preprocess_documents


def test_preprocessing():

    # Charger les documents
    documents = load_documents()

    # Nettoyer les documents
    processed = preprocess_documents(documents)

    print("\n========== RESULTAT DU TEST ==========")

    for i, document in enumerate(processed[:3], start=1):

        print(f"\n--- Page {i} ---")
        print("Source :", document["source"])
        print("Page :", document["page"])
        print("Texte nettoyé :")
        print(document["text"][:500])

    print("\nNombre total de pages nettoyées :", len(processed))

    print("\n========== FIN DU TEST ==========")


if __name__ == "__main__":
    test_preprocessing()
