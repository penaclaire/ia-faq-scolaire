
import requests

OLLAMA_URL = "http://localhost:11434/api/embeddings"
EMBEDDING_MODEL = "nomic-embed-text"


def get_embedding(text: str, is_query: bool = False) -> list[float]:
    """
    Transforme un texte en vecteur numérique
    grâce au modèle nomic-embed-text.

    is_query=False : texte provenant d'un document.
    is_query=True : question posée par un utilisateur.
    """

    if is_query:
        text = "search_query: " + text
    else:
        text = "search_document: " + text

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": EMBEDDING_MODEL,
            "prompt": text
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    return data["embedding"]
