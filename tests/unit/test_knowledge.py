from app.rag.index import search
from app.rag.ingestion import ingest_text
from app.services.knowledge import retrieve


def test_retrieval_returns_real_citations():
    evidence = retrieve("idempotency repeated transfer")
    assert evidence
    assert all(item.source and item.evidence_id and item.text for item in evidence)


def test_retrieval_reports_no_matches():
    assert retrieve("unrelated moon geology") == []


def test_ingestion_persists_and_retrieves_chunk(tmp_path, monkeypatch):
    monkeypatch.setenv("RAG_INDEX_DIR", str(tmp_path / "rag"))
    result = ingest_text("uploaded.md", "Synthetic requirement for idempotent transfer validation.")
    assert result["chunks_created"] == 1
    assert search("idempotent transfer validation")
