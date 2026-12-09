
# Assistant FAQ Scolaire – Intelligence Artificielle

## Présentation

Assistant conversationnel intelligent permettant de répondre aux questions des parents, élèves et personnels d'un établissement scolaire à partir de documents officiels.

Le projet repose sur une architecture RAG (Retrieval-Augmented Generation) : il recherche les informations pertinentes dans une base documentaire avant de générer une réponse avec un modèle de langage local.

## Fonctionnalités

- Importation de documents PDF, DOCX et TXT.
- Extraction automatique du contenu des documents.
- Découpage des textes en segments (chunking).
- Transformation des textes en vecteurs avec Nomic Embed Text.
- Stockage et recherche sémantique avec ChromaDB.
- Génération de réponses avec Qwen 2.5.
- Interface conversationnelle avec Streamlit.
- Ajout et suppression de documents depuis l'interface d'administration.
- Détection des documents déjà enregistrés.
- Reconstruction de la base vectorielle.

## Technologies utilisées

- Python
- Streamlit
- Ollama
- Qwen 2.5
- Nomic Embed Text
- ChromaDB
- Requests
- PyPDF
- Python-docx

## Architecture du projet

```text
ia-faq-scolaire/
│
├── app/
│   ├── ingestion.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vectorstore.py
│   ├── generator.py
│   ├── document_manager.py
│   └── main.py
│
├── documents/
│   ├── faq_ecole.txt
│   └── calendrier_scolaire.txt
│
├── data/
│   └── chroma_db/
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Cloner le projet

```bash
git clone URL_DU_DEPOT
cd ia-faq-scolaire
```

### 2. Créer un environnement virtuel

```bash
python -m venv .venv
```

### 3. Activer l'environnement virtuel

Sous Windows PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 5. Installer Ollama

Télécharger Ollama :

https://ollama.com/

Puis télécharger les modèles :

```bash
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
```

### 6. Lancer l'application

```bash
streamlit run app/main.py
```

L'application sera accessible à l'adresse :

http://localhost:8501

## Fonctionnement du RAG

1. L'utilisateur pose une question.
2. Le système transforme la question en vecteur numérique.
3. ChromaDB recherche les passages les plus pertinents.
4. Les passages retrouvés sont transmis au modèle Qwen.
5. Le modèle génère une réponse à partir du contexte documentaire.

## Objectif du projet

Ce projet constitue une mise en pratique de mes compétences en intelligence artificielle générative, traitement automatique de documents, recherche sémantique et développement Python.

## Auteur

Projet personnel réalisé dans le cadre de mon apprentissage en Intelligence Artificielle et Data.
