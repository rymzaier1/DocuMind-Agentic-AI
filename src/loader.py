
from pathlib import Path
import pymupdf


# Chemin racine du projet
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Dossier des documents PDF
DOCUMENTS_FOLDER = PROJECT_ROOT / "data" / "documents"


def load_documents(folder_path=None):
    """
    Charge les PDF et extrait le texte page par page.

    Retourne une liste de dictionnaires contenant :
    - text : texte extrait
    - source : nom du PDF
    - page : numéro de page
    """

    folder = Path(folder_path) if folder_path else DOCUMENTS_FOLDER

    if not folder.is_absolute():
        folder = PROJECT_ROOT / folder

    if not folder.exists():
        raise FileNotFoundError(
            f"Dossier documentaire introuvable : {folder}"
        )

    pdf_files = sorted(folder.glob("*.pdf"))

    if not pdf_files:
        raise ValueError(
            f"Aucun fichier PDF trouvé dans : {folder}"
        )

    documents = []

    for pdf_path in pdf_files:

        try:
            with pymupdf.open(pdf_path) as pdf:

                for page_number, page in enumerate(pdf, start=1):

                    text = page.get_text("text").strip()

                    if text:
                        documents.append({
                            "text": text,
                            "source": pdf_path.name,
                            "page": page_number
                        })

        except Exception as error:
            print(f"Erreur avec {pdf_path.name} : {error}")

    print("Chargement terminé.")
    print("PDF trouvés :", len(pdf_files))
    print("Pages exploitables :", len(documents))

    return documents
