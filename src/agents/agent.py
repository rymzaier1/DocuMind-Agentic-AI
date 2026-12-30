
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import InMemorySaver

from src.tools.document_tool import search_documents
from src.tools.sql_tool import search_sql_database
from src.tools.web_tool import search_web


# Modèle principal
llm = ChatOllama(
    model="llama3.1:8b",
    temperature=0
)

# Trois outils de recherche
tools = [
    search_documents,
    search_sql_database,
    search_web
]

# Instructions de l'agent
SYSTEM_PROMPT = """
Tu es DocuMind Agent, un assistant intelligent de recherche
et d'analyse d'informations.

Tu disposes de trois outils :
1. search_documents : recherche dans les documents PDF.
2. search_sql_database : recherche dans la base SQLite.
3. search_web : recherche sur Internet.

SELECTION DES OUTILS :
- Réponds directement aux salutations.
- Réponds directement aux informations déjà présentes
  dans la conversation.
- N'utilise aucun outil pour une information déjà connue.
- Utilise search_documents pour les questions sur les PDF.
- Utilise search_sql_database pour les données structurées.
- Utilise search_web pour les informations récentes.
- Combine plusieurs outils si la question nécessite
  plusieurs sources.

FIABILITE :
- Ne fabrique aucune information.
- Utilise uniquement les résultats réellement obtenus.
- Distingue les sources PDF, SQL et Web.
- Signale les informations manquantes.
- RAG signifie Retrieval-Augmented Generation.

REPONSES :
- Réponds en français.
- Pour les PDF, indique le fichier et la page.
- Pour SQL, indique les résultats.
- Pour le Web, indique les URL.
- Signale les limites des recherches.
"""

# Mémoire conversationnelle
memory = InMemorySaver()

# Création de l'agent LangGraph
agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt=SYSTEM_PROMPT,
    checkpointer=memory
)


def reflect_on_answer(question, answer, sources):
    """Vérifie la réponse à partir des résultats des outils."""

    if not sources:
        return answer

    evidence = "\n\n".join(
        f"Outil : {source['tool']}\n"
        f"Résultat : {source['result']}"
        for source in sources
    )

    prompt = f"""
Tu es un vérificateur de réponses.

Question :
{question}

Réponse proposée :
{answer}

Résultats réellement obtenus :
{evidence}

Vérifie la réponse.
- Corrige les informations non justifiées.
- N'invente aucune information.
- Signale les informations manquantes.
- Réponds clairement en français.

Réponse vérifiée :
"""

    try:
        result = llm.invoke(prompt)
        return result.content.strip()
    except Exception as error:
        print(f"Erreur de vérification : {error}")
        return answer


def ask_agent(question: str, session_id: str = "default"):
    """Interroge l'agent et retourne réponse et traces."""

    if not question or not question.strip():
        return {
            "answer": "Veuillez saisir une question.",
            "tools": [],
            "sources": []
        }

    try:
        result = agent.invoke(
            {
                "messages": [
                    {"role": "user", "content": question}
                ]
            },
            config={
                "configurable": {
                    "thread_id": session_id
                },
                "recursion_limit": 10
            }
        )

        messages = result.get("messages", [])

        if not messages:
            return {
                "answer": "Aucune réponse générée.",
                "tools": [],
                "sources": []
            }

        # Messages du tour actuel uniquement
        start_index = max(
            (
                i for i, message in enumerate(messages)
                if getattr(message, "type", "") == "human"
                and getattr(message, "content", "") == question
            ),
            default=-1
        )

        current_messages = messages[start_index + 1:]

        response = messages[-1].content

        tools_used = []
        sources = []

        for message in current_messages:

            for call in getattr(message, "tool_calls", []):
                tools_used.append(call["name"])

            if getattr(message, "type", "") == "tool":
                sources.append({
                    "tool": message.name,
                    "result": message.content
                })

        # Vérification après recherche
        verified_response = reflect_on_answer(
            question,
            response,
            sources
        )

        return {
            "answer": verified_response,
            "tools": list(dict.fromkeys(tools_used)),
            "sources": sources
        }

    except Exception as error:
        print(f"Erreur de l'agent : {error}")

        return {
            "answer": f"Erreur pendant le traitement : {error}",
            "tools": [],
            "sources": []
        }
