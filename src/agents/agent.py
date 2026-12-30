
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import InMemorySaver

from src.tools.document_tool import search_documents
from src.tools.sql_tool import search_sql_database
from src.tools.web_tool import search_web


# ==================================================
# 1. MODELE PRINCIPAL
# ==================================================

llm = ChatOllama(
    model="llama3.1:8b",
    temperature=0
)

tools = [
    search_documents,
    search_sql_database,
    search_web
]

SYSTEM_PROMPT = """
Tu es DocuMind Agent, un assistant intelligent de recherche.

Tu disposes de trois outils :
1. search_documents : recherche dans les PDF.
2. search_sql_database : recherche dans SQLite.
3. search_web : recherche sur Internet.

Règles :
- Réponds directement aux salutations.
- Utilise les outils adaptés aux questions.
- Combine les outils si nécessaire.
- N'invente aucune information.
- Réponds en français.
- Pour les PDF, indique le fichier et la page.
- Pour SQL, indique les résultats.
- Pour le Web, indique les URL.
"""

memory = InMemorySaver()

agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt=SYSTEM_PROMPT,
    checkpointer=memory
)


# ==================================================
# 2. DEUXIEME AGENT : VERIFICATION
# ==================================================

@tool
def inspect_evidence(evidence: str) -> str:
    """Fournit les résultats des outils au vérificateur."""
    return evidence



VERIFIER_PROMPT = """
Tu es DocuMind Verification Agent.

Tu vérifies les réponses de l'agent principal
en comparant les réponses avec les preuves fournies.

Règles obligatoires :
- Ne valide jamais une réponse sans vérifier les preuves.
- Pour une question demandant le nombre de thèmes,
  distingue le nombre de thèmes du nombre de relations
  entre documents et thèmes.
- Une requête COUNT(*) avec plusieurs tables jointes
  peut compter les relations et non les thèmes distincts.
- Si nécessaire, explique cette différence.
- Ne transforme jamais un résultat SQL incorrect
  en information certaine.
- N'invente aucune donnée.
- Réponds en français.
- Utilise inspect_evidence avant de répondre.
"""


verification_agent = create_react_agent(
    model=llm,
    tools=[inspect_evidence],
    prompt=VERIFIER_PROMPT
)


def reflect_on_answer(question, answer, sources):
    """Deuxième agent chargé de vérifier la réponse."""

    if not sources:
        return answer

    evidence = "\n\n".join(
        f"Outil : {source['tool']}\n"
        f"Résultat : {source['result']}"
        for source in sources
    )

    prompt = f"""
Question : {question}

Réponse proposée :
{answer}

Preuves disponibles :
{evidence}

Produis la réponse finale vérifiée.
"""

    try:
        result = verification_agent.invoke({
            "messages": [
                {"role": "user", "content": prompt}
            ]
        })

        return result["messages"][-1].content.strip()

    except Exception as error:
        print(f"Erreur du deuxième agent : {error}")
        return answer


# ==================================================
# 3. FONCTION PRINCIPALE
# ==================================================

def ask_agent(question: str, session_id: str = "default"):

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
