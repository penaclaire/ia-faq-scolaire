
import requests
import re
from datetime import datetime, timedelta

from app.vectorstore import search_documents


OLLAMA_URL = "http://localhost:11434/api/generate"
LLM_MODEL = "qwen2.5:1.5b"


def calculate_arrival_time(context: str):
    """
    Calcule l'heure d'arrivée à partir du règlement scolaire.
    """

    # Rechercher l'heure de début des cours
    start_match = re.search(
        r"cours commencent à (\d{1,2})h(\d{2})?",
        context,
        re.IGNORECASE
    )

    # Rechercher le nombre de minutes avant les cours
    delay_match = re.search(
        r"au moins (\d+) minutes? avant le début des cours",
        context,
        re.IGNORECASE
    )

    if not start_match or not delay_match:
        return None

    heure = int(start_match.group(1))
    minutes = int(start_match.group(2) or 0)
    avance = int(delay_match.group(1))

    debut_cours = datetime(2026, 1, 1, heure, minutes)

    arrivee = debut_cours - timedelta(minutes=avance)

    return arrivee.strftime("%Hh%M")


def generate_answer(question: str) -> str:
    """
    Génère une réponse à partir des informations
    retrouvées dans ChromaDB.
    """

    # 1. Rechercher les passages pertinents
    results = search_documents(question, n_results=3)

    documents = results.get("documents", [[]])[0]
    distances = results.get("distances", [[]])[0]

    print("\n--- ANALYSE DE LA RECHERCHE ---")

    for i, (document, distance) in enumerate(
        zip(documents, distances)
    ):
        print(f"\nPassage {i + 1}")
        print(f"Distance : {distance:.4f}")
        print(document[:150])
        print("--------------------------------\n")

    if not documents:
        return "Je ne trouve pas d'information permettant de répondre à cette question dans les documents disponibles."

    # 2. Construire le contexte
    context = "\n\n".join(documents)
    # Calcul automatique de l'heure d'arrivée
    if re.search(r"arriver|arrivée|arrive", question, re.IGNORECASE):

        heure_arrivee = calculate_arrival_time(context)

        if heure_arrivee:
            return (
                f"Selon le règlement, votre enfant doit "
                f"arriver au plus tard à {heure_arrivee}."
            )
    # 3. Préparer les instructions pour Qwen
    prompt = f"""
Tu es un assistant FAQ professionnel pour un établissement scolaire.

CONSIGNES :
1. Réponds uniquement à partir du CONTEXTE.
2. Respecte exactement les informations du règlement.
3. Ne confonds jamais l'heure de début des cours et l'heure d'arrivée.
4. Lorsqu'une arrivée est demandée avant une heure donnée,
   soustrais la durée indiquée.
5. Pour le contexte indiquant un début des cours à 8h00
   et une arrivée 15 minutes avant, réponds 7h45.
6. Ne donne pas d'explication de calcul si elle risque
   d'introduire une contradiction.
7. N'invente aucune information.
8. Si la réponse est absente du contexte, réponds :
   "Je ne trouve pas cette information dans les documents de l'établissement."

FORMAT :
- Réponse courte.
- Français correct et poli.
- Une réponse directe à la question.

CONTEXTE :
{context}

QUESTION :
{question}

RÉPONSE :
"""

    # 4. Envoyer la question à Qwen
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    # 5. Récupérer la réponse
    data = response.json()

    return data["response"].strip()
