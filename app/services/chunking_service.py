
import re


def chunk_text(
    text: str,
    chunk_size: int = 700,
    overlap: int = 100
) -> list[dict]:

    # Validate input
    if not isinstance(text, str) or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    # Clean excessive newlines
    text = re.sub(r"\n{3,}", "\n\n", text)

    chunks = []
    start = 0
    text_length = len(text)
    section = "resume"

    while start < text_length:

        end = min(start + chunk_size, text_length)

        chunk = text[start:end].strip()

        if chunk:

            match = re.search(
                r"(?m)^([A-Z][A-Za-z &]{2,25})\s*$",
                chunk
            )

            if match:
                section = match.group(1).lower()

            chunks.append({
                "section": section,
                "chunk_text": chunk,
                "page_number": None
            })

        # Stop when the complete text has been processed
        if end >= text_length:
            break

        # Move forward with overlap
        start = end - overlap

    return chunks
