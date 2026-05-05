from dataclasses import dataclass

from src.document_reader import DocumentSection


@dataclass
class TextChunk:
    """A smaller searchable piece of a document. Ke lata from doc reader ha ke batla e kopane"""

    source: str
    location: str
    text: str


def split_text(text: str, chunk_size: int = 900, overlap: int = 150) -> list[str]:
    """
    Split text into overlapping chunks.

    Overlap helps preserve meaning when an important sentence sits near the
    boundary between two chunks.
    """
    clean_text = " ".join(text.split())
    if not clean_text:
        return []

    chunks = []
    start = 0

    while start < len(clean_text):
        end = start + chunk_size
        chunk = clean_text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(clean_text):
            break

        start = max(0, end - overlap)

    return chunks


def chunk_documents(
    sections: list[DocumentSection],
    chunk_size: int = 900,
    overlap: int = 150,
) -> list[TextChunk]:
    """Split extracted document sections into searchable chunks."""
    chunks: list[TextChunk] = []

    for section in sections:
        for chunk_index, chunk_text in enumerate(
            split_text(section.text, chunk_size=chunk_size, overlap=overlap),
            start=1,
        ):
            chunks.append(
                TextChunk(
                    source=section.source,
                    location=f"{section.location}, chunk {chunk_index}",
                    text=chunk_text,
                )
            )

    return chunks
