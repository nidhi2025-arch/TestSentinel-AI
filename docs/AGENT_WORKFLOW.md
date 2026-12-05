# Seven-agent workflow

`app/agents/workflow.py` runs a bounded deterministic sequence:

1. `requirement_classifier`
2. `evidence_retriever`
3. `test_designer`
4. `automation_generator`
5. `security_reviewer`
6. `defect_analyst`
7. `report_builder`

Each agent contributes a trace entry. The API persists one `workflow_events` row per agent and exposes them at `/api/v1/workflows/{run_id}/events`. The structured artifact is explicitly non-executable. No agent runs shell commands, imports generated code, or claims that tests executed.
