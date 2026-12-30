
from langchain_core.tools import tool
from src.retrieval import retrieve_chunks


@tool
def search_documents(question: str) -> str:
    """
    Recherche des informations pertinentes dans les documents PDF
    du système DocuMind AI.
    """
    if not question.strip():
        return "La question ne peut pas être vide."

    chunks = retrieve_chunks(question, top_k=5)

    if not chunks:
        return "Aucun passage n'a été trouvé dans les documents."

    results = []

    for chunk in chunks:
        results.append(
            f"Source : {chunk['source']}\n"
            f"Page : {chunk['page']}\n"
            f"Passage : {chunk['text']}\n"
        )

    return "\n---\n".join(results)
