"""End-to-end mock workflow composition and traceable artifact generation."""

from app.agents.workflow import run_workflow
from app.evaluation.metrics import evaluate


def execute_design(requirement: str, event_sink=None) -> dict:
    state = run_workflow(requirement, event_sink=event_sink)
    tests = state.get("scenarios", [])
    evidence = state.get("evidence", [])
    metric = evaluate(tests, {state.get("run_id", "")}, {item["source_id"] for item in evidence})
    # Export is structured JSON data, never executable code.
    artifact = state.get("artifact") or {
        "format": "testsentinel.test-spec.v1",
        "run_id": state.get("run_id"),
        "tests": tests,
    }
    return {
        "run_id": state.get("run_id"),
        "status": state.get("status"),
        "classification": state.get("classification"),
        "provider": "mock",
        "evidence": evidence,
        "scenarios": tests,
        "review": state.get("review"),
        "metrics": metric,
        "artifact": artifact,
        "defects": state.get("defects", []),
        "report": state.get("report", {}),
        "agent_trace": state.get("agent_trace", []),
    }
