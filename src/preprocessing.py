
import re
import unicodedata


def clean_text(text):
    """
    Nettoie le texte extrait d'un document PDF.
    """

    if not text:
        return ""

    # Normalisation Unicode
    text = unicodedata.normalize("NFKC", text)

    # Corriger les mots coupés en fin de ligne
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)

    # Remplacer les caractères de contrôle
    text = "".join(
        char if char.isprintable() or char in "\n\t" else " "
        for char in text
    )

    # Normaliser les espaces horizontaux
    text = re.sub(r"[ \t]+", " ", text)

    # Supprimer les espaces autour des retours à la ligne
    text = re.sub(r" *\n *", "\n", text)

    # Réduire les retours à la ligne excessifs
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Supprimer les espaces au début et à la fin
    text = text.strip()

    return text


def preprocess_documents(documents):
    """
    Nettoie tous les documents extraits.

    Conserve les métadonnées :
    source et page.
    """

    processed_documents = []

    for document in documents:

        cleaned = clean_text(document["text"])

        # Ignorer les pages vides
        if not cleaned:
            continue

        processed_documents.append({
            "text": cleaned,
            "source": document["source"],
            "page": document["page"]
        })

    print("\n========== PREPROCESSING ==========")
    print("Pages avant nettoyage :", len(documents))
    print("Pages après nettoyage :", len(processed_documents))

    return processed_documents
