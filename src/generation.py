
import requests
from src.retrieval import check_context_relevance

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"


def build_prompt(question, chunks):
    """Construit le prompt à partir de la question et des chunks récupérés."""

    context = ""

    for i, chunk in enumerate(chunks, start=1):
        context += (
            f"\n[Passage {i}]\n"
            f"Source : {chunk['source']}\n"
            f"Page : {chunk['page']}\n"
            f"Contenu : {chunk['text']}\n"
        )

    prompt = f"""
Tu es DocuMind AI, un assistant spécialisé dans
la recherche d'informations dans des documents.

Réponds à la question en utilisant uniquement
les informations présentes dans le contexte.

Si le contexte ne contient pas la réponse,
indique clairement :
"Je ne trouve pas cette information dans les documents fournis."

Ne crée pas d'informations et ne fais pas de suppositions.
Réponds de manière claire et concise en français.
Indique les sources utilisées.

CONTEXTE :
{context}

QUESTION :
{question}

RÉPONSE :
"""

    return prompt


def generate_answer(question, chunks):
    """Vérifie le contexte puis génère une réponse avec Ollama."""

    if not chunks:
        return {
            "answer": "Aucun passage pertinent n'a été trouvé dans le corpus.",
            "sources": []
        }

    if not check_context_relevance(chunks, threshold=0.45):
        return {
            "answer": (
                "Je ne trouve pas cette information dans les "
                "documents fournis."
            ),
            "sources": []
        }

    prompt = build_prompt(question, chunks)

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1
                }
            },
            timeout=180
        )

        response.raise_for_status()

        answer = response.json()["response"].strip()

        sources = [
            {
                "source": chunk["source"],
                "page": chunk["page"]
            }
            for chunk in chunks
        ]

        # Éliminer les sources en double
        unique_sources = []
        seen = set()

        for source in sources:
            key = (source["source"], source["page"])

            if key not in seen:
                seen.add(key)
                unique_sources.append(source)

        return {
            "answer": answer,
            "sources": unique_sources
        }

    except requests.RequestException as error:
        return {
            "answer": f"Erreur de communication avec Ollama : {error}",
            "sources": []
        }
