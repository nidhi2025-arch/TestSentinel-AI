"""Persistent hybrid retrieval with optional FAISS acceleration.

Curated knowledge and ingested chunks are stored in SQLite. When optional AI
dependencies are installed, a FAISS index and JSON metadata sidecar are built
under ``RAG_INDEX_DIR``. Keyword retrieval remains deterministic and available
without model downloads.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from sqlalchemy import select

from app.database.db import SessionLocal
from app.database.models import KnowledgeChunk
from app.services.knowledge import DOCUMENTS


def _index_dir() -> Path:
    return Path(os.getenv("RAG_INDEX_DIR", "data/rag_index"))


@dataclass(frozen=True)
class RetrievedChunk:
    source_id: str
    source: str
    text: str
    score: float
    method: str


def _documents() -> list[dict]:
    records = [
        {"source_id": source_id, "source": source, "text": text, "document_id": source_id}
        for source_id, source, text in DOCUMENTS
    ]
    try:
        with SessionLocal() as session:
            chunks = session.scalars(select(KnowledgeChunk)).all()
            records.extend(
                {
                    "source_id": chunk.chunk_id,
                    "source": chunk.source_name,
                    "text": chunk.content,
                    "document_id": chunk.document_id,
                }
                for chunk in chunks
            )
    except Exception:
        # Retrieval must remain usable while the database is being initialized.
        pass
    return records


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _keyword_search(query: str, documents: list[dict], limit: int) -> list[RetrievedChunk]:
    terms = _tokens(query)
    results = []
    for document in documents:
        overlap = len(terms & _tokens(document["text"]))
        if overlap:
            results.append(
                RetrievedChunk(
                    document["source_id"],
                    document["source"],
                    document["text"],
                    overlap / max(len(terms), 1),
                    "persistent_keyword",
                )
            )
    return sorted(results, key=lambda item: item.score, reverse=True)[:limit]


@lru_cache(maxsize=1)
def _embedding_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(os.getenv("RAG_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"))


def rebuild_index() -> dict:
    """Persist metadata for all chunks and a FAISS index when optional deps exist."""
    documents = _documents()
    index_dir = _index_dir()
    index_file = index_dir / "knowledge.faiss"
    metadata_file = index_dir / "metadata.json"
    index_dir.mkdir(parents=True, exist_ok=True)
    metadata_file.write_text(json.dumps(documents, indent=2), encoding="utf-8")
    result = {"documents": len(documents), "index": str(index_file), "method": "keyword_fallback"}
    try:
        import faiss

        model = _embedding_model()
        vectors = model.encode([item["text"] for item in documents], normalize_embeddings=True)
        index = faiss.IndexFlatIP(vectors.shape[1])
        index.add(vectors)
        faiss.write_index(index, str(index_file))
        result["method"] = "faiss"
    except (ImportError, RuntimeError, OSError, ValueError):
        if index_file.exists():
            index_file.unlink()
    return result


def _load_persistent() -> tuple[object, list[dict]] | None:
    index_file = _index_dir() / "knowledge.faiss"
    metadata_file = _index_dir() / "metadata.json"
    if not index_file.exists() or not metadata_file.exists():
        return None
    try:
        import faiss

        documents = json.loads(metadata_file.read_text(encoding="utf-8"))
        return faiss.read_index(str(index_file)), documents
    except (ImportError, OSError, ValueError, json.JSONDecodeError):
        return None


def search(query: str, limit: int = 5) -> list[RetrievedChunk]:
    documents = _documents()
    persistent = _load_persistent()
    if persistent:
        try:
            index, indexed_documents = persistent
            model = _embedding_model()
            scores, positions = index.search(
                model.encode([query], normalize_embeddings=True), min(limit, len(indexed_documents))
            )
            return [
                RetrievedChunk(
                    indexed_documents[pos]["source_id"],
                    indexed_documents[pos]["source"],
                    indexed_documents[pos]["text"],
                    float(score),
                    "faiss",
                )
                for score, pos in zip(scores[0], positions[0], strict=True)
                if pos >= 0
            ]
        except (ImportError, RuntimeError, OSError, ValueError):
            pass
    return _keyword_search(query, documents, limit)
