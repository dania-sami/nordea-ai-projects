from __future__ import annotations

from pathlib import Path
from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KnowledgeRetriever:
    def __init__(self, knowledge_base_path: str) -> None:
        text = Path(knowledge_base_path).read_text(encoding="utf-8")
        self.chunks = [chunk.strip() for chunk in text.split("\n\n") if chunk.strip()]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(self.chunks)

    def search(self, query: str, top_k: int = 3) -> List[str]:
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix).flatten()
        ranked = sorted(enumerate(scores), key=lambda item: item[1], reverse=True)
        return [self.chunks[idx] for idx, score in ranked[:top_k] if score > 0]
