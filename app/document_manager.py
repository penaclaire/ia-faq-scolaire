import hashlib
from pathlib import Path

from app.ingestion import extract_text
from app.chunking import chunk_text
from app.vectorstore import add_documents, document_exists


def calculate_file_hash(file_path: str) -> str:
    """
    Calcule l'empreinte SHA-256 d'un fichier.
    """

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as fichier:

        for bloc in iter(
            lambda: fichier.read(4096),
            b""
        ):
            sha256.update(bloc)

    return sha256.hexdigest()

def process_document(file_path: str):
    """
    Traite un document et l'enregistre
    dans la base vectorielle sans doublon.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document introuvable : {path}"
        )

    # 1. Calculer l'empreinte du fichier
    file_hash = calculate_file_hash(str(path))

    # 2. Vérifier si le document existe déjà
    if document_exists(file_hash):
        return {
            "status": "duplicate",
            "message": "Ce document existe déjà dans la base."
        }

    # 3. Extraire le texte
    texte = extract_text(str(path))

    # 4. Découper le texte
    chunks = chunk_text(texte)

    # 5. Ajouter les chunks dans ChromaDB
    add_documents(
        chunks,
        source=path.name,
        file_hash=file_hash
    )

    return {
        "status": "success",
        "chunks": len(chunks),
        "message": "Document ajouté avec succès."
    }

    """
    Traite un document et l'enregistre
    dans la base vectorielle.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document introuvable : {path}"
        )

    # 1. Extraire le texte
    texte = extract_text(str(path))

    # 2. Découper le texte
    chunks = chunk_text(texte)

    # 3. Ajouter les chunks dans ChromaDB
    add_documents(
        chunks,
        source=path.name
    )

    return len(chunks)

def rebuild_all_documents():
    """
    Reconstruit la base vectorielle à partir
    de tous les documents du dossier documents.
    """

    from app.vectorstore import rebuild_database

    dossier = Path("documents")

    documents = []

    for fichier in dossier.iterdir():

        if not fichier.is_file():
            continue

        if fichier.suffix.lower() not in [".pdf", ".docx", ".txt"]:
            continue

        # Calculer l'empreinte du fichier
        file_hash = calculate_file_hash(str(fichier))

        # Extraire le texte
        texte = extract_text(str(fichier))

        # Découper le texte
        chunks = chunk_text(texte)

        documents.append({
            "source": fichier.name,
            "file_hash": file_hash,
            "chunks": chunks
        })

    # Reconstruire la base
    rebuild_database(documents)

    return len(documents)
