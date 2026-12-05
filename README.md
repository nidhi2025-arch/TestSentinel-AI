<div align="center">
  <img src="docs/assets/animations/neural-banner.svg" width="100%" alt="Animated purple neural network TestSentinel AI banner" />
  <img src="docs/assets/branding/mark.svg" width="92" alt="TestSentinel AI shield mark" />
  <h1>TESTSENTINEL <span style="color:#8B5CF6">AI</span></h1>
  <p><b>Evidence-aware quality engineering for synthetic banking systems</b></p>
  <p>Python · FastAPI · Streamlit · LangGraph · RAG · MCP · Pytest</p>
  <p><a href="https://nidhi2025-arch.github.io/TestSentinel-AI/">Watch the cinematic project explainer</a> · <a href="https://nidhi2025-arch.github.io/TestSentinel-AI/demo.html">Open deterministic browser simulation</a></p>
  <p><a href="https://github.com/nidhi2025-arch/TestSentinel-AI/actions/workflows/ci.yml"><img src="https://github.com/nidhi2025-arch/TestSentinel-AI/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI status" /></a></p>
</div>

<p align="center"><b>90-second cinematic explainer · rendered in optimized chapters</b></p>

<img src="docs/assets/animations/01-architecture-agents.gif" width="100%" alt="Animated chapter: luxury brand reveal, architecture and seven-agent orchestration" />
<img src="docs/assets/animations/02-rag-providers.gif" width="100%" alt="Animated chapter: document ingestion, retrieval evidence, model providers and structured context" />
<img src="docs/assets/animations/03-test-traceability.gif" width="100%" alt="Animated chapter: requirements transformed into test cases with traceability" />
<img src="docs/assets/animations/04-mcp-security-evaluation.gif" width="100%" alt="Animated chapter: MCP tools, human approval, execution safeguards and evaluation" />

<p align="center"><a href="docs/index.html">Open the interactive cinematic presentation</a> · <a href="docs/demo.html">Try the deterministic browser simulation</a></p>

> The presentation and browser demo are static, deterministic portfolio experiences. They do not claim to run the Python backend or a live LLM. The Python application is the source implementation; its runtime and CI status must be checked from the actual host or repository checks.

Latest verified GitHub Actions run: **19 tests passed, 0 failed, 74% coverage; Ruff passed** (commit `bd4a63a`). CI runs on each push and pull request.

## What this project explores

Software teams spend time translating business requirements into scenarios, automation, regression coverage and defect reports. TestSentinel AI explores a governed assistant workflow that connects requirements to source evidence and structured test specifications, with human review and fail-closed execution policy.

### Experience

- [Cinematic explainer](docs/index.html) — animated, keyboard-accessible presentation with architecture scenes.
- [Browser demo](docs/demo.html) — client-side deterministic simulation. No backend calls, no model calls, no persisted approval.
- Python application — FastAPI API and Streamlit dashboard, available for local development; see [setup](docs/ENVIRONMENT_SETUP.md).

## Product visuals

<p align="center"><img src="docs/assets/architecture/orbits.svg" width="780" alt="Conceptual agent network; seven target roles are shown, current graph has four nodes" /></p>
<p align="center"><img src="docs/assets/architecture/rag.svg" width="850" alt="RAG pipeline concept diagram" /></p>

The diagrams are conceptual architecture illustrations. Current limits are recorded in [Progress](docs/PROGRESS.md) and [Final audit](docs/FINAL_AUDIT.md). No screenshots are included because no verified screenshot of a running deployed experience is available.

## Architecture

```mermaid
flowchart LR
  User[Quality engineer] --> UI[Streamlit dashboard]
  UI --> API[FastAPI service]
  API --> Workflow[Bounded workflow]
  Workflow --> Retrieval[Evidence retrieval]
  Retrieval --> Store[(SQLite metadata and runs)]
  Workflow --> Models[Mock or optional model provider]
  Workflow --> Review[Human review and audit]
  Review --> Safety[Execution disabled until isolation is verified]
```

### Workflow and evidence

```mermaid
sequenceDiagram
  participant Q as QE
  participant A as API
  participant G as Workflow
  participant K as Knowledge
  participant R as Reviewer
  Q->>A: Submit synthetic requirement
  A->>G: Analyze and design structured scenarios
  G->>K: Retrieve source-linked evidence
  K-->>G: Matching chunks or insufficient evidence
  G-->>A: Scenarios, traceability, review signals
  A-->>Q: Persisted run and downloadable specification
  Q->>R: Review artifact hash
  R-->>A: Record approve or reject decision
  Note over A,R: Generated-code execution remains disabled
```

## Engineering showcase

| Competency | Why it matters | Current project implementation | Trade-off / status |
|---|---|---|---|
| Generative AI provider boundary | Keeps orchestration independent of vendor | `app/providers/` | Adapters are optional and runtime-unverified; mock is no-cost default |
| Structured outputs | Makes generated artifacts inspectable | Pydantic schemas in `app/schemas/` | Schema validity does not guarantee correctness |
| Agent workflow | Separates analysis, retrieval, design and review concerns | `app/agents/workflow.py` | Current graph is four nodes, not seven production agents |
| RAG and citations | Grounds scenarios in supplied source text | `app/rag/`, `app/services/knowledge.py` | Local SQLite chunks and lexical fallback; durable FAISS indexing is not complete |
| Human review | Keeps a person in control of sensitive decisions | `app/security/approval.py`, approval/audit models and endpoints | Demo reviewer identity is not authenticated; do not expose approval endpoint publicly |
| Quality evaluation | Turns outputs into measurable checks | `app/evaluation/metrics.py` | No benchmark scores are claimed; full reproducible benchmark is pending |
| Safe automation | Prevents arbitrary generated code from running | `app/execution/policy.py` | Fail-closed; execution remains disabled |
| MCP | Exposes scoped tools to compatible clients | `app/mcp/` | Tool surface is narrow; authorization and audit hardening remain |
| API and persistence | Provides typed service boundary and workflow history | `app/main.py`, `app/database/` | SQLite is for local demo scale |

More detailed [architecture](docs/ARCHITECTURE.md), [RAG design](docs/RAG_DESIGN.md), [agent workflow](docs/AGENT_WORKFLOW.md), [MCP notes](docs/MCP_INTEGRATION.md), [security](docs/SECURITY.md), and [evaluation](docs/EVALUATION.md).

## Run locally

Windows PowerShell from the repository root:

```powershell
.\scripts\setup.ps1
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

In a second terminal:

```powershell
.\.venv\Scripts\python.exe -m streamlit run frontend/app.py
```

API docs: `http://127.0.0.1:8000/docs` · Dashboard: `http://localhost:8501`.

Run checks with `.\scripts\verify.ps1`. Runtime test and coverage evidence should be taken from the latest actual host run; see [test report](reports/TEST_RESULTS.md).

## Safety and limitations

- Synthetic records only; do not add real customer data.
- Default provider mode is mock; optional paid providers require credentials set outside source control.
- No silent provider fallback.
- Generated-code execution is disabled. No verified sandboxed runner is configured.
- Static demo approvals are not authenticated or persisted; backend reviewer identity also requires authentication before public exposure.
- Do not deploy the current API publicly until authentication, rate limiting, upload protections and cross-user isolation are implemented.
- Free hosting may sleep or reset local files. The app currently uses SQLite and is not production multi-user storage.
- Public demo URL: not deployed. This repository has no verified publication/deployment at this time.

## Developer

**Nidhi Dongre** · Data Engineer | Generative AI | Agentic AI | Intelligent Automation
[GitHub](https://github.com/nidhi2025-arch) · [LinkedIn](https://www.linkedin.com/in/nidhi-dongre-604698270/)

## License

MIT license for original project code; see [LICENSE](LICENSE). Third-party dependencies retain their own licenses.
