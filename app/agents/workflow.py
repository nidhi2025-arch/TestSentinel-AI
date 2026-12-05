"""Bounded seven-agent quality-engineering workflow.

The default path is deterministic and mock-first. Each agent has one bounded
responsibility, emits a checkpoint event through the optional event sink, and
never executes generated code.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TypedDict
from uuid import uuid4

from app.evaluation.metrics import evaluate
from app.rag.index import search

AGENT_NAMES = [
    "requirement_classifier",
    "evidence_retriever",
    "test_designer",
    "automation_generator",
    "security_reviewer",
    "defect_analyst",
    "report_builder",
]
EventSink = Callable[[str, str, dict], None]


class WorkflowState(TypedDict, total=False):
    requirement: str
    run_id: str
    classification: str
    evidence: list[dict]
    scenarios: list[dict]
    artifact: dict
    review: dict
    defects: list[dict]
    metrics: dict
    report: dict
    status: str
    error: str
    agent_trace: list[str]
    correction_count: int


def _emit(state: WorkflowState, agent: str, status: str, details: dict, sink: EventSink | None) -> None:
    state.setdefault("agent_trace", []).append(agent)
    if sink:
        sink(agent, status, {**details, "run_id": state.get("run_id")})


def requirement_classifier(state: WorkflowState, sink: EventSink | None = None) -> WorkflowState:
    text = state["requirement"].lower()
    classification = (
        "security_requirement"
        if any(word in text for word in ("auth", "secret", "permission"))
        else "business_requirement"
    )
    state.update({"classification": classification, "run_id": state.get("run_id", uuid4().hex)})
    _emit(state, "requirement_classifier", "completed", {"classification": classification}, sink)
    return state


def evidence_retriever(state: WorkflowState, sink: EventSink | None = None) -> WorkflowState:
    evidence = [item.__dict__ for item in search(state["requirement"])]
    state["evidence"] = evidence
    _emit(state, "evidence_retriever", "completed", {"evidence_count": len(evidence)}, sink)
    return state


def test_designer(state: WorkflowState, sink: EventSink | None = None) -> WorkflowState:
    evidence = state.get("evidence", [])
    scenarios = []
    for index, (category, title, expected) in enumerate(
        (
            ("positive", "Valid transaction", "Valid input is accepted without an unintended state change."),
            ("negative", "Rejected invalid transaction", "Invalid input is rejected with a safe error."),
            ("boundary", "Daily limit boundary", "The documented limit boundary is enforced consistently."),
            ("security", "Sensitive data handling", "Sensitive values are not exposed in responses or logs."),
        ),
        start=1,
    ):
        scenarios.append(
            {
                "test_id": f"T-{index:03}",
                "category": category,
                "title": title,
                "requirement": state["run_id"],
                "expected_result": expected,
                "evidence": [item["source_id"] for item in evidence],
            }
        )
    state["scenarios"] = scenarios
    _emit(state, "test_designer", "completed", {"scenario_count": len(scenarios)}, sink)
    return state


def automation_generator(state: WorkflowState, sink: EventSink | None = None) -> WorkflowState:
    state["artifact"] = {
        "format": "testsentinel.test-spec.v1",
        "run_id": state["run_id"],
        "tests": state.get("scenarios", []),
        "execution": "disabled_until_isolated_runner_verified",
    }
    _emit(state, "automation_generator", "completed", {"artifact_format": state["artifact"]["format"]}, sink)
    return state


def security_reviewer(state: WorkflowState, sink: EventSink | None = None) -> WorkflowState:
    evidence_ids = {item["source_id"] for item in state.get("evidence", [])}
    valid_citations = all(
        set(item.get("evidence", [])) <= evidence_ids for item in state.get("scenarios", [])
    )
    review = {
        "citation_ids_valid": valid_citations,
        "evidence_available": bool(evidence_ids),
        "scenario_count": len(state.get("scenarios", [])),
        "execution_allowed": False,
    }
    state["review"] = review
    state["status"] = "reviewed" if valid_citations and evidence_ids else "needs_review"
    _emit(state, "security_reviewer", "completed", review, sink)
    return state


def defect_analyst(state: WorkflowState, sink: EventSink | None = None) -> WorkflowState:
    defects = []
    if any(item.get("category") == "negative" for item in state.get("scenarios", [])):
        defects.append(
            {
                "defect_id": "DEF-001",
                "status": "not_executed",
                "message": "Execution is disabled; no runtime defect claim is made.",
            }
        )
    state["defects"] = defects
    state["metrics"] = evaluate(
        state.get("scenarios", []),
        {state.get("run_id", "")},
        {item["source_id"] for item in state.get("evidence", [])},
    )
    _emit(state, "defect_analyst", "completed", {"defect_count": len(defects)}, sink)
    return state


def report_builder(state: WorkflowState, sink: EventSink | None = None) -> WorkflowState:
    state["report"] = {
        "run_id": state["run_id"],
        "status": state.get("status", "needs_review"),
        "evidence_count": len(state.get("evidence", [])),
        "scenario_count": len(state.get("scenarios", [])),
        "execution": "disabled",
    }
    _emit(state, "report_builder", "completed", state["report"], sink)
    return state


def run_workflow(requirement: str, event_sink: EventSink | None = None) -> WorkflowState:
    """Run exactly seven bounded agents with no unbounded retry or execution."""
    state: WorkflowState = {"requirement": requirement, "run_id": uuid4().hex, "correction_count": 0}
    for agent in (
        requirement_classifier,
        evidence_retriever,
        test_designer,
        automation_generator,
        security_reviewer,
        defect_analyst,
        report_builder,
    ):
        agent(state, event_sink)
    return state
