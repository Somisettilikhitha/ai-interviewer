import re

from pypdf import PdfReader


def extract_pdf(path) -> str:
    reader = PdfReader(str(path))
    if getattr(reader, "is_encrypted", False):
        raise ValueError("ENCRYPTED_PDF")
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    text = "\n\n".join(pages)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
