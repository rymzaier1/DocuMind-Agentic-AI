from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_chunks(documents, chunk_size=1000, chunk_overlap=150):
    """
    Découpe les documents nettoyés en chunks
    et conserve les métadonnées de chaque page.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for document in documents:
        text = document["text"]

        # Découpage du texte de chaque page
        text_chunks = splitter.split_text(text)

        for index, chunk_text in enumerate(text_chunks):
            chunks.append({
                "id": f"chunk_{len(chunks) + 1}",
                "text": chunk_text,
                "source": document["source"],
                "page": document["page"],
                "chunk_index": index
            })

    print("\n========== CHUNKING ==========")
    print("Pages traitées :", len(documents))
    print("Taille maximale :", chunk_size, "caractères")
    print("Chevauchement :", chunk_overlap, "caractères")
    print("Nombre total de chunks :", len(chunks))

    return chunks