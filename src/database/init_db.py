
import sqlite3
from pathlib import Path

# Chemin de la base de données SQLite
DB_PATH = Path(__file__).resolve().parents[2] / "database" / "sql" / "documind.db"


def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Activation des clés étrangères
    cursor.execute("PRAGMA foreign_keys = ON")

    # Table des documents
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            description TEXT
        )
    """)

    # Table des thèmes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)

    # Table de liaison entre documents et thèmes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document_topics (
            document_id INTEGER,
            topic_id INTEGER,
            PRIMARY KEY (document_id, topic_id),
            FOREIGN KEY (document_id) REFERENCES documents(id),
            FOREIGN KEY (topic_id) REFERENCES topics(id)
        )
    """)

    # Insertion des documents disponibles
    documents = [
        (
            "rag.pdf",
            "Retrieval-Augmented Generation",
            "Document scientifique consacré à l'approche RAG."
        ),
        (
            "sentence_bert.pdf",
            "Sentence-BERT",
            "Document consacré aux représentations vectorielles de phrases."
        ),
        (
            "dense_passage_retrieval.pdf",
            "Dense Passage Retrieval",
            "Document consacré à la recherche dense de passages."
        )
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO documents
        (filename, title, description)
        VALUES (?, ?, ?)
    """, documents)

    # Insertion des thèmes
    topics = [
        ("RAG",),
        ("Sentence-BERT",),
        ("Dense Passage Retrieval",),
        ("Embeddings",),
        ("Semantic Search",)
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO topics (name)
        VALUES (?)
    """, topics)

    # Association des documents avec leurs thèmes
    relations = [
        ("rag.pdf", "RAG"),
        ("rag.pdf", "Embeddings"),
        ("sentence_bert.pdf", "Sentence-BERT"),
        ("sentence_bert.pdf", "Embeddings"),
        ("sentence_bert.pdf", "Semantic Search"),
        ("dense_passage_retrieval.pdf", "Dense Passage Retrieval"),
        ("dense_passage_retrieval.pdf", "RAG")
    ]

    for filename, topic_name in relations:
        cursor.execute("""
            INSERT OR IGNORE INTO document_topics
            (document_id, topic_id)
            SELECT d.id, t.id
            FROM documents d, topics t
            WHERE d.filename = ? AND t.name = ?
        """, (filename, topic_name))

    connection.commit()
    connection.close()

    print("Base de données SQL initialisée avec succès !")
    print(f"Emplacement : {DB_PATH}")


if __name__ == "__main__":
    initialize_database()
