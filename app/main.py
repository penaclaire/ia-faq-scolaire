
import streamlit as st

from app.generator import generate_answer
from app.document_manager import process_document
from app.vectorstore import list_documents, delete_document

# Configuration de la page
st.set_page_config(
    page_title="Assistant FAQ - École Saint-Michel",
    page_icon="🎓",
    layout="centered"
)


# En-tête de l'application
st.title("🎓 Assistant FAQ scolaire")

st.subheader("École Saint-Michel")

st.write(
    "Bienvenue sur notre assistant intelligent ! "
    "Posez vos questions concernant les horaires, "
    "les inscriptions, les absences et la scolarité."
)

st.divider()


# Espace d'administration
with st.expander("⚙️ Administration - Ajouter un document"):

    st.write(
        "Importez un document pour enrichir "
        "la base de connaissances de l'assistant."
    )

    fichier = st.file_uploader(
        "Choisir un document",
        type=["pdf", "docx", "txt"]
    )

    if fichier is not None:

        if st.button("Ajouter le document"):

            # Enregistrer temporairement le fichier
            chemin = f"documents/{fichier.name}"

            with open(chemin, "wb") as f:
                f.write(fichier.getbuffer())

            try:

                with st.spinner("Traitement du document..."):

                    resultat = process_document(chemin)

                # Vérifier si le document existe déjà
                if resultat["status"] == "duplicate":

                    st.warning(resultat["message"])

                else:

                    st.success(
                        f"{resultat['message']} "
                        f"{resultat['chunks']} chunks enregistrés."
                    )

            except Exception as erreur:

                st.error(
                    f"Erreur lors du traitement : {erreur}"
                )

    st.divider()

   
    st.divider()

    st.subheader("📚 Documents enregistrés")

    try:
        documents = list_documents()

        if documents:

            for document in documents:

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write(f"📄 {document}")

                with col2:

                    if st.button(
                        "🗑️ Supprimer",
                        key=f"delete_{document}"
                    ):

                        delete_document(document)

                        st.success(
                            f"Document '{document}' supprimé."
                        )

                        st.rerun()

        else:
            st.info("Aucun document enregistré.")

    except Exception as erreur:

        st.error(
            f"Impossible de gérer les documents : {erreur}"
        )

# Bouton pour commencer une nouvelle conversation
if st.button("🗑️ Nouvelle conversation"):

    st.session_state.messages = []
    st.rerun()


# Initialisation de l'historique
if "messages" not in st.session_state:
    st.session_state.messages = []


# Message d'accueil
if not st.session_state.messages:

    st.info(
        "Bonjour ! Comment pouvons-nous vous aider aujourd'hui ?"
    )


# Affichage de l'historique
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Zone de saisie
question = st.chat_input(
    "Écrivez votre question ici..."
)


# Traitement de la question
if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Recherche dans les documents de l'école..."):

            try:
                reponse = generate_answer(question)

            except Exception as erreur:

                reponse = (
                    "Une erreur est survenue. "
                    "Veuillez réessayer."
                )

                st.error(str(erreur))

        st.markdown(reponse)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reponse
        
    })


# Pied de page
st.divider()

st.caption(
    "Assistant FAQ scolaire – École Saint-Michel | "
    "Les réponses sont basées sur les documents de l'établissement."
)
