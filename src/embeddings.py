
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

_model = None


def load_embedding_model():
    """Charge le modèle une seule fois."""
    global _model

    if _model is None:
        print("Chargement du modèle :", MODEL_NAME)
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def generate_embeddings(chunks):
    """Transforme les textes des chunks en vecteurs numériques."""
    if not chunks:
        raise ValueError("Aucun chunk à encoder.")

    model = load_embedding_model()

    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    print("\n========== EMBEDDINGS ==========")
    print("Nombre de chunks encodés :", len(embeddings))
    print("Dimension des vecteurs :", embeddings.shape[1])

    return embeddings
