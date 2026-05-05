import os
import warnings
from dataclasses import dataclass

import numpy as np


os.environ.setdefault("HF_HOME", ".hf_cache")
warnings.filterwarnings("ignore", category=FutureWarning, module="huggingface_hub.file_download")

from sentence_transformers import SentenceTransformer

from src.chunking import TextChunk

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@dataclass
class SearchResult:
    """One matching chunk returned by semantic search."""

    chunk: TextChunk
    score: float


class LocalEmbeddingSearch:
    """Small in-memory embedding search engine for local documents."""

    def __init__(self, model_name: str = MODEL_NAME):
        self.model = SentenceTransformer(model_name)
        self.chunks: list[TextChunk] = []
        self.embeddings: np.ndarray | None = None

    def build_index(self, chunks: list[TextChunk]) -> None:
        """Create embeddings for all chunks and keep them in memory."""
        self.chunks = chunks
        texts = [chunk.text for chunk in chunks]

        self.embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

    def search(self, question: str, top_k: int = 3) -> list[SearchResult]:
        """Return the chunks whose meaning is closest to the question."""
        if self.embeddings is None:
            raise RuntimeError("Search index has not been built yet.")

        question_embedding = self.model.encode(
            [question],
            convert_to_numpy=True,
            normalize_embeddings=True,
        )[0]

        scores = np.dot(self.embeddings, question_embedding)
        best_indexes = np.argsort(scores)[::-1][:top_k]

        return [
            SearchResult(chunk=self.chunks[index], score=float(scores[index]))
            for index in best_indexes
        ]
