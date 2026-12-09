
import re


def chunk_text(
    text: str,
    chunk_size: int = 500
) -> list[str]:
    """
    Découpe un texte en morceaux en respectant
    autant que possible les paragraphes et les phrases.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size doit être positif.")

    # Nettoyer les espaces inutiles
    text = text.strip()

    # Séparer le document en paragraphes
    paragraphs = re.split(r"\n\s*\n", text)

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        paragraph = paragraph.strip()

        if not paragraph:
            continue

        # Si le paragraphe dépasse la taille maximale,
        # le découper en phrases
        if len(paragraph) > chunk_size:

            sentences = re.split(
                r"(?<=[.!?])\s+",
                paragraph
            )

        else:
            sentences = [paragraph]

        for sentence in sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            # Si une phrase dépasse encore la limite,
            # la découper en mots
            if len(sentence) > chunk_size:

                words = sentence.split()

                for word in words:

                    if (
                        current_chunk
                        and len(current_chunk) + len(word) + 1 > chunk_size
                    ):
                        chunks.append(current_chunk.strip())
                        current_chunk = ""

                    current_chunk += word + " "

                continue

            # Ajouter la phrase au morceau actuel
            if (
                current_chunk
                and len(current_chunk) + len(sentence) + 1 > chunk_size
            ):
                chunks.append(current_chunk.strip())
                current_chunk = ""

            current_chunk += sentence + " "

    # Ajouter le dernier morceau
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks
