
from src.retrieval import retrieve_chunks, check_context_relevance


def test_retrieval():

    question = "What is Retrieval-Augmented Generation?"

    chunks = retrieve_chunks(question, top_k=5)

    print("\n========== RETRIEVAL ==========")
    print("Question :", question)
    print("Nombre de chunks récupérés :", len(chunks))

    for i, chunk in enumerate(chunks, start=1):
        print(f"\n--- Chunk {i} ---")
        print("ID :", chunk["id"])
        print("Source :", chunk["source"])
        print("Page :", chunk["page"])
        print("Distance :", round(chunk["distance"], 4))
        print("Contenu :", chunk["text"][:400])

    relevant = check_context_relevance(chunks)

    print("\nContexte pertinent :", relevant)
    print("\n========== FIN DU TEST ==========")


if __name__ == "__main__":
    test_retrieval()
