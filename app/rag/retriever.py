import math
import re
from collections import Counter

from langchain_core.documents import Document

TOKEN_PATTERN = re.compile(r"\w+", re.UNICODE)


def _tokens(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


class LocalRetriever:
    """Retriever TF-IDF nhỏ gọn, không cần vector database hay API key."""

    def __init__(self, documents: list[Document]):
        self.documents = documents
        tokenized = [_tokens(doc.page_content) for doc in documents]
        total = max(len(documents), 1)
        document_frequency = Counter(token for words in tokenized for token in set(words))
        self.idf = {
            token: math.log((total + 1) / (frequency + 1)) + 1
            for token, frequency in document_frequency.items()
        }
        self.vectors = [self._vector(words) for words in tokenized]

    def _vector(self, words: list[str]) -> dict[str, float]:
        counts = Counter(words)
        return {word: count * self.idf.get(word, 1.0) for word, count in counts.items()}

    @staticmethod
    def _cosine(left: dict[str, float], right: dict[str, float]) -> float:
        dot = sum(value * right.get(word, 0.0) for word, value in left.items())
        left_norm = math.sqrt(sum(value * value for value in left.values()))
        right_norm = math.sqrt(sum(value * value for value in right.values()))
        return dot / (left_norm * right_norm) if left_norm and right_norm else 0.0

    def search(self, query: str, top_k: int = 3) -> list[tuple[Document, float]]:
        query_vector = self._vector(_tokens(query))
        ranked = sorted(
            zip(self.documents, self.vectors),
            key=lambda pair: self._cosine(query_vector, pair[1]),
            reverse=True,
        )
        return [
            (document, round(self._cosine(query_vector, vector), 4))
            for document, vector in ranked[:top_k]
            if self._cosine(query_vector, vector) > 0
        ]

