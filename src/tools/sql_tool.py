
import sqlite3
import re
from pathlib import Path
from urllib.parse import quote

from langchain_ollama import ChatOllama
from langchain_core.tools import tool


DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "database" / "sql" / "documind.db"
)

llm = ChatOllama(
    model="qwen2.5:1.5b",
    temperature=0
)

DATABASE_SCHEMA = """
Tables :
documents(id, filename, title, description)
topics(id, name)
document_topics(document_id, topic_id)

Relations :
documents.id = document_topics.document_id
topics.id = document_topics.topic_id
"""


def generate_sql(question: str) -> str:
    prompt = f"""
Transforme la question en requête SQLite.

{DATABASE_SCHEMA}

Règles :
- Génère uniquement une requête SELECT.
- Utilise uniquement les tables et colonnes indiquées.
- JOIN, WHERE, GROUP BY, ORDER BY et COUNT sont autorisés.
- N'invente aucune colonne.
- Retourne uniquement le SQL.

Question : {question}

SQL :
"""
    response = llm.invoke(prompt)
    return response.content.strip()


def validate_sql(query: str) -> bool:
    query = query.strip()

    if not query:
        return False

    # Une seule instruction SELECT
    if not re.match(r"(?is)^SELECT\b", query):
        return False

    # Refuser les commentaires et instructions multiples
    if "--" in query or "/*" in query or "*/" in query:
        return False

    if ";" in query.rstrip(";"):
        return False

    # Refuser les mots-clés dangereux
    forbidden = (
        r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|"
        r"ATTACH|DETACH|PRAGMA|VACUUM|TRIGGER|REINDEX)\b"
    )

    if re.search(forbidden, query, re.IGNORECASE):
        return False

    # Vérifier les tables mentionnées
    tables = re.findall(
        r"\b(?:FROM|JOIN)\s+([A-Za-z_][A-Za-z0-9_]*)",
        query,
        re.IGNORECASE
    )

    allowed = {
        "documents",
        "topics",
        "document_topics"
    }

    if not tables:
        return False

    return all(table.lower() in allowed for table in tables)


def execute_sql(query: str):
    uri = (
        "file:"
        + quote(str(DB_PATH.resolve()).replace("\\", "/"))
        + "?mode=ro"
    )

    connection = sqlite3.connect(
        uri,
        uri=True,
        timeout=5
    )

    allowed_tables = {
        "documents",
        "topics",
        "document_topics"
    }

    def authorize(action, arg1, arg2, database, trigger):
        if action == sqlite3.SQLITE_SELECT:
            return sqlite3.SQLITE_OK

        if action == sqlite3.SQLITE_READ:
            if arg1 and arg1.lower() in allowed_tables:
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY

        if action == sqlite3.SQLITE_FUNCTION:
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    try:
        connection.set_authorizer(authorize)

        connection.set_progress_handler(
            lambda: 1,
            10000
        )

        cursor = connection.execute(query)

        if cursor.description is None:
            raise ValueError("Aucun résultat retourné.")

        columns = [
            description[0]
            for description in cursor.description
        ]

        rows = cursor.fetchmany(50)

        return columns, rows

    finally:
        connection.close()


@tool
def search_sql_database(question: str) -> str:
    """Recherche dans la base SQLite en lecture seule."""

    if not question or not question.strip():
        return "Veuillez fournir une question."

    try:
        sql_query = generate_sql(question)

        sql_query = (
            sql_query
            .replace("```sql", "")
            .replace("```", "")
            .strip()
        )

        if not validate_sql(sql_query):
            return "Requête SQL refusée par les règles de sécurité."

        columns, rows = execute_sql(sql_query)

        results = [
            dict(zip(columns, row))
            for row in rows
        ]

        return (
            f"SQL généré : {sql_query}\n"
            f"Résultats : {results}"
        )

    except Exception as error:
        return f"Erreur lors de la recherche SQL : {error}"
