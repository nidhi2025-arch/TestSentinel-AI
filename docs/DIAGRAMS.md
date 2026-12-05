# GitHub-compatible architecture diagrams

These diagrams use GitHub-supported Mermaid flowcharts and sequence diagrams. Purple illustrations are available as static SVGs in `assets/architecture/`; the SVGs remain the visual fallback if a Markdown renderer disables Mermaid.

## Seven-agent orchestration

```mermaid
flowchart LR
  Input[Requirement input] --> Analyst[Requirement analyst]
  Analyst --> Retrieval[Knowledge retrieval]
  Retrieval --> Designer[Test design]
  Designer --> Automation[Test automation]
  Automation --> Reviewer[Quality reviewer]
  Reviewer -->|Needs revision| Designer
  Reviewer -->|Accepted for human review| Human[Human reviewer]
  Human --> Defect[Defect intelligence]
  Defect --> Reporter[Report generation]
```

This is the target role flow; current source has a smaller bounded workflow graph. The diagram does not imply all seven specialized agents are implemented.

## Retrieval-augmented generation

```mermaid
flowchart LR
  Document[Source document] --> Validate[Validate and extract text]
  Validate --> Chunk[Chunk and assign stable IDs]
  Chunk --> Embed[Optional local embeddings]
  Embed --> Vector[FAISS vector index]
  Chunk --> Metadata[(SQLite metadata)]
  Query[Requirement query] --> Search[Hybrid retrieval]
  Vector --> Search
  Metadata --> Search
  Search --> Evidence[Evidence with source citation]
```

## Model provider boundary

```mermaid
flowchart LR
  Workflow[Workflow agent] --> Gateway[Provider gateway]
  Gateway --> Mock[Deterministic mock]
  Gateway --> GPT[Optional GPT provider]
  Gateway --> Claude[Optional Claude provider]
  Gateway --> Ollama[Optional Ollama provider]
  Gateway --> Schema[Pydantic output validation]
```

Provider selection is explicit. Errors do not silently switch to mock output.

## MCP tool access

```mermaid
sequenceDiagram
  participant Agent as Workflow agent
  participant Client as MCP client
  participant Policy as Tool policy
  participant Server as MCP server
  Agent->>Client: Request named tool
  Client->>Policy: Validate tool and input
  Policy->>Server: Forward approved request
  Server-->>Client: Return scoped result
  Client-->>Agent: Return result with audit context
```

The current MCP example exposes curated knowledge search. It does not expose arbitrary shell or host file access.

## Human approval and execution gate

```mermaid
flowchart LR
  Artifact[Structured test artifact] --> Digest[Compute artifact digest]
  Digest --> Review[Human review decision]
  Review -->|Reject| AuditReject[Record rejection]
  Review -->|Approve| Verify[Verify digest and expiry]
  Verify --> Gate[Execution policy gate]
  Gate -->|Isolation unavailable| Disabled[Execution disabled]
```

## Test generation lifecycle

```mermaid
flowchart LR
  Requirement[Business requirement] --> Evidence[Retrieve evidence]
  Evidence --> Scenarios[Positive negative boundary security tests]
  Scenarios --> Trace[Requirement traceability]
  Trace --> Review[Quality review]
  Review --> Export[Structured test specification export]
  Export --> Approval[Human approval]
```

## CI and Pages publication

```mermaid
flowchart LR
  Push[Push or pull request] --> Install[Install declared dependencies]
  Install --> Compile[Compile source]
  Compile --> Lint[Ruff lint]
  Lint --> Tests[Pytest and coverage]
  Push --> Render[Render GIF chapters]
  Render --> Assets[Commit generated GIF assets]
  Assets --> Pages[Deploy static docs with GitHub Pages]
```
