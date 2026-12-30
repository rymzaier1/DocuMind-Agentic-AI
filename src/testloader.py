
from src.loader import load_documents


def test_loader():

    documents = load_documents()

    print("\n========== RESULTAT DU TEST ==========")

    print("Nombre de pages extraites :", len(documents))

    for i, document in enumerate(documents[:3], start=1):

        print(f"\n--- Document {i} ---")
        print("Source :", document["source"])
        print("Page :", document["page"])
        print("Texte :")
        print(document["text"][:500])

    print("\n========== FIN DU TEST ==========")


if __name__ == "__main__":
    test_loader()
