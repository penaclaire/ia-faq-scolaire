from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_text(file_path: str) -> str:
    """
    Extrait le texte d'un document PDF, Word ou TXT.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document introuvable : {path}"
        )

    extension = path.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(str(path))
        pages = []

        for page in reader.pages:
            text = page.extract_text() or ""
            pages.append(text)

        content = "\n".join(pages)

    elif extension == ".docx":
        document = Document(str(path))
        content = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    elif extension == ".txt":
        content = path.read_text(encoding="utf-8")

    else:
        raise ValueError(
            f"Format non pris en charge : {extension}"
        )

    if not content.strip():
        raise ValueError(
            "Aucun texte trouvé dans le document."
        )

    return content
