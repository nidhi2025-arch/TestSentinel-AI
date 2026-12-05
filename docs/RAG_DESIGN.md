# RAG design

Curated synthetic requirements, API rules, defect notes and regression tests have stable IDs and source paths in `app/services/knowledge.py`. Retrieval uses keyword overlap. An optional FAISS + sentence-transformer query implementation exists in `app/rag/index.py`, but currently constructs its index per query, with no ingestion or durable index. Citations contain actual source IDs and paths. Missing matches return an empty list; callers must report insufficient evidence.
