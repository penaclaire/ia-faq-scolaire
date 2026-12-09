
import chromadb
from pathlib import Path
import uuid

from app.embeddings import get_embedding


# Emplacement de stockage de la base vectorielle
DB_PATH = Path("data/chroma_db")

# Création du client ChromaDB persistant
client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

# Création ou récupération de la collection
collection = client.get_or_create_collection(
    name="faq_ecole",
    embedding_function=None
)


def document_exists(file_hash: str) -> bool:
    """
    Vérifie si un document avec cette empreinte
    existe déjà dans ChromaDB.
    """

    results = collection.get(
        where={
            "file_hash": file_hash
        },
        limit=1
    )

    return len(results["ids"]) > 0


def list_documents():
    """
    Récupère la liste des documents enregistrés
    dans la base vectorielle.
    """

    results = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:

        if metadata:

            source = metadata.get("source")

            if source:
                documents[source] = True

    return list(documents.keys())

def delete_document(source: str):
    """
    Supprime tous les chunks associés
    à un document dans ChromaDB.
    """

    collection.delete(
        where={
            "source": source
        }
    )

    print(
        f"Document '{source}' supprimé de la base."
    )


def add_documents(
    chunks: list[str],
    source: str,
    file_hash: str
):
    """
    Ajoute les chunks d'un document dans ChromaDB
    avec son nom et son empreinte numérique.
    """

    if not chunks:
        raise ValueError("Aucun texte à enregistrer.")

    embeddings = [
        get_embedding(chunk)
        for chunk in chunks
    ]

    ids = [
        str(uuid.uuid4())
        for _ in chunks
    ]

    metadatas = [
        {
            "source": source,
            "chunk_index": i,
            "file_hash": file_hash
        }
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(
        f"{len(chunks)} chunks du document "
        f"'{source}' enregistrés."
    )

def search_documents(question: str, n_results: int = 3):
    """
    Recherche les passages les plus pertinents
    par rapport à une question.
    """

    question_embedding = get_embedding(question, is_query=True)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=n_results
    )

    return results


def rebuild_database(documents: list[dict]):
    """
    Reconstruit entièrement la collection
    avec les documents et leurs métadonnées.
    """

    global collection

    # Supprimer l'ancienne collection
    client.delete_collection("faq_ecole")

    # Créer une nouvelle collection
    collection = client.create_collection(
        name="faq_ecole",
        embedding_function=None
    )

    total_chunks = 0

    # Traiter chaque document
    for document in documents:

        chunks = document["chunks"]

        if not chunks:
            continue

        # Générer les embeddings
        embeddings = [
            get_embedding(chunk)
            for chunk in chunks
        ]

        # Générer des identifiants uniques
        ids = [
            str(uuid.uuid4())
            for _ in chunks
        ]

        # Ajouter les métadonnées
        metadatas = [
            {
                "source": document["source"],
                "chunk_index": i,
                "file_hash": document["file_hash"]
            }
            for i in range(len(chunks))
        ]

        # Enregistrer dans ChromaDB
        collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )

        total_chunks += len(chunks)

    print(
        f"Base reconstruite : {total_chunks} chunks enregistrés."
    )


