"""Persistent keyword retrieval over ingested document chunks."""

import json
import re

from sqlalchemy import select

from app.database.db import SessionLocal
from app.database.models import KnowledgeChunk


def hybrid_search(query: str, limit: int = 5) -> list[dict]:
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    with SessionLocal() as session:
        rows = session.scalars(select(KnowledgeChunk)).all()
    results = []
    for row in rows:
        overlap = len(terms & set(re.findall(r"[a-z0-9]+", row.content.lower())))
        if overlap:
            results.append(
                {
                    "evidence_id": row.chunk_id,
                    "document_id": row.document_id,
                    "source": row.source_name,
                    "text": row.content,
                    "score": overlap / max(len(terms), 1),
                    "metadata": json.loads(row.metadata_json),
                    "method": "persistent_keyword",
                }
            )
    return sorted(results, key=lambda item: item["score"], reverse=True)[:limit]
