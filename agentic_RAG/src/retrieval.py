"""Bounded, in-process knowledge retrieval for the demo agent."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{1,63}")
_SUPPORTED_SUFFIXES = {".md", ".txt"}
MAX_QUERY_LENGTH = 4_000
MAX_DOCUMENTS = 1_000


@dataclass(frozen=True)
class KnowledgeDocument:
    """A bounded knowledge chunk with citation metadata."""

    content: str
    source: str


def _tokens(text: str) -> list[str]:
    return [token.casefold() for token in _TOKEN_PATTERN.findall(text)]


def _chunk_text(text: str, chunk_size: int) -> list[str]:
    normalized = text.strip()
    if not normalized:
        return []
    return [
        normalized[start : start + chunk_size].strip()
        for start in range(0, len(normalized), chunk_size)
        if normalized[start : start + chunk_size].strip()
    ]


def load_documents(directory: str | Path, chunk_size: int = 1_200) -> list[KnowledgeDocument]:
    """Load supported local files and split them into bounded citation-ready chunks."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be positive")

    root = Path(directory).resolve()
    if not root.is_dir():
        raise ValueError(f"Knowledge directory does not exist: {directory}")

    documents: list[KnowledgeDocument] = []
    for path in sorted(root.rglob("*")):
        if len(documents) >= MAX_DOCUMENTS or not path.is_file():
            continue
        if path.suffix.casefold() not in _SUPPORTED_SUFFIXES:
            continue
        relative_source = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        documents.extend(
            KnowledgeDocument(content=chunk, source=relative_source)
            for chunk in _chunk_text(text, chunk_size)
        )
    return documents[:MAX_DOCUMENTS]


class KnowledgeBase:
    """A small TF-IDF-like lexical index suitable for the local demo."""

    def __init__(self, documents: list[KnowledgeDocument]) -> None:
        self._documents = list(documents)
        self._term_frequencies = [Counter(_tokens(document.content)) for document in documents]
        document_frequency = Counter(
            token for frequencies in self._term_frequencies for token in frequencies
        )
        self._inverse_document_frequency = {
            token: math.log((1 + len(documents)) / (1 + frequency)) + 1
            for token, frequency in document_frequency.items()
        }

    @classmethod
    def from_texts(cls, texts: list[tuple[str, str]]) -> "KnowledgeBase":
        """Build an index from explicit `(source, content)` pairs."""
        documents = [
            KnowledgeDocument(content=content.strip(), source=source)
            for source, content in texts
            if content.strip()
        ]
        return cls(documents)

    @classmethod
    def from_directory(cls, directory: str | Path, chunk_size: int = 1_200) -> "KnowledgeBase":
        """Build an index from a local knowledge directory."""
        return cls(load_documents(directory, chunk_size=chunk_size))

    def search(self, query: str, limit: int = 4) -> list[KnowledgeDocument]:
        """Return the highest-scoring chunks with at least one matching token."""
        if not isinstance(query, str) or len(query) > MAX_QUERY_LENGTH:
            raise ValueError(f"query must be a string no longer than {MAX_QUERY_LENGTH} characters")
        if limit < 1:
            return []

        query_terms = Counter(_tokens(query))
        scored: list[tuple[float, int]] = []
        for index, frequencies in enumerate(self._term_frequencies):
            score = sum(
                count * self._inverse_document_frequency.get(term, 0.0)
                for term, count in query_terms.items()
                if term in frequencies
            )
            if score > 0:
                scored.append((score, index))

        scored.sort(key=lambda item: (-item[0], self._documents[item[1]].source))
        return [self._documents[index] for _, index in scored[:limit]]