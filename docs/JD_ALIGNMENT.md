# Role alignment

| Capability | Phase 1 evidence | Later planned work |
|---|---|---|
| Python engineering | Modular package, typed configuration, API | Agent and domain services |
| Quality engineering | Pytest and coverage configuration | Test design, execution, defect benchmarking |
| Generative AI | Provider settings default to mock | GPT/Claude/Ollama gateway and agents |
| RAG | Package boundaries documented | FAISS evidence retrieval |
| API engineering | FastAPI health and system endpoints | Workflow and domain APIs |
| Responsible AI/security | Safe defaults, secret handling, security docs | Guardrails, approval, isolated execution |
| DevOps | Git repository and CI workflow | Docker deployment and hardened CI |
| Observability | JSON logs and request IDs | Agent traces, tokens, latency, evaluations |
| Requirement analysis | Mock workflow classification and traceable response | Clarification workflow and acceptance extraction |
| GPT/Claude | Optional adapter source in `app/providers/adapters.py` | Host tests with credentials are optional and not run |
| Prompt engineering/token budgets | Not implemented | Prompt version registry and per-agent token enforcement |
| LangGraph | `app/agents/workflow.py` bounded four-node graph | Seven-agent specialization/checkpoint persistence pending |
| MCP | `app/mcp/server.py`, `client.py` knowledge tool | Authorization, caller identity and audit coverage pending |
| Human review | Persistent decision/audit API and artifact digest | Authenticated identity and anti-replay execution approval pending |
| Evaluation | Deterministic metrics and persistence | Versioned benchmark and comparative model evaluation pending |
