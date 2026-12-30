
from src.retrieval import retrieve_chunks
from src.generation import generate_answer


def test_generation():

    question = "Pourquoi transformer les phrases en vecteurs est-il utile pour rechercher des informations similaires ?"

    print("\n========== QUESTION ==========")
    print(question)

    # Recherche des cinq passages pertinents
    chunks = retrieve_chunks(question, top_k=5)

    print("\nNombre de passages récupérés :", len(chunks))

    # Génération de la réponse
    result = generate_answer(question, chunks)

    print("\n========== REPONSE GENERÉE ==========")
    print(result["answer"])

    print("\n========== SOURCES UTILISEES ==========")

    for source in result["sources"]:
        print(
            "Document :", source["source"],
            "| Page :", source["page"]
        )

    print("\n========== FIN DU TEST ==========")


if __name__ == "__main__":
    test_generation()
