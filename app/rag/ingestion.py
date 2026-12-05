"""Validated local document ingestion with stable IDs."""

import hashlib
import json
import re
from pathlib import Path

from app.database.db import SessionLocal
from app.database.models import KnowledgeChunk
from app.rag.index import rebuild_index

MAX_DOCUMENT_BYTES = 1_000_000
ALLOWED_SUFFIXES = {".txt", ".md", ".json"}


def chunk_text(text: str, *, size: int = 900, overlap: int = 100) -> list[str]:
    if size < 1 or overlap < 0 or overlap >= size:
        raise ValueError("Require size > overlap >= 0")
    normalized = re.sub(r"\s+", " ", text).strip()
    return [
        normalized[i : i + size]
        for i in range(0, len(normalized), size - overlap)
        if normalized[i : i + size]
    ]


def ingest_text(name: str, text: str, metadata: dict | None = None) -> dict:
    if len(text.encode("utf-8")) > MAX_DOCUMENT_BYTES:
        raise ValueError("Document exceeds 1 MB limit")
    document_id = hashlib.sha256((name + "\0" + text).encode()).hexdigest()
    records = []
    for index, part in enumerate(chunk_text(text)):
        chunk_id = hashlib.sha256(f"{document_id}:{index}:{part}".encode()).hexdigest()
        records.append(
            KnowledgeChunk(
                chunk_id=chunk_id,
                document_id=document_id,
                source_name=Path(name).name[:255],
                content=part,
                metadata_json=json.dumps(metadata or {}, sort_keys=True),
            )
        )
    with SessionLocal.begin() as session:
        for record in records:
            session.merge(record)
    index_status = rebuild_index()
    return {
        "document_id": document_id,
        "chunks_created": len(records),
        "source": Path(name).name,
        "index": index_status,
    }


def ingest_file(filename: str, data: bytes) -> dict:
    if Path(filename).suffix.lower() not in ALLOWED_SUFFIXES:
        raise ValueError("Only TXT, Markdown and JSON files are supported")
    if len(data) > MAX_DOCUMENT_BYTES:
        raise ValueError("Document exceeds 1 MB limit")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Document must be UTF-8 text") from exc
    return ingest_text(filename, text, {"suffix": Path(filename).suffix.lower()})
