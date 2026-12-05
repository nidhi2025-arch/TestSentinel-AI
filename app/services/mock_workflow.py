"""Deterministic, explicitly labeled mock requirement-to-test workflow."""

from uuid import uuid4

from app.schemas.workflow import AnalysisResponse, TestScenario


def analyze_requirement(requirement: str) -> AnalysisResponse:
    """Produce repeatable illustrative scenarios; this is not an LLM result."""
    requirement.strip()
    rid = "REQ-" + uuid4().hex[:8].upper()
    specs = [
        (
            "positive",
            "Valid transaction is accepted",
            "A valid transaction is accepted according to the supplied requirement.",
        ),
        (
            "negative",
            "Invalid transaction is rejected",
            "An invalid transaction is rejected without an unintended state change.",
        ),
        (
            "boundary",
            "Transaction boundary is enforced",
            "The documented limit boundary is handled consistently.",
        ),
        (
            "security",
            "Sensitive values are protected",
            "Sensitive values are not exposed in responses or logs.",
        ),
    ]
    cases = [
        TestScenario(
            test_id=f"T-{i:03d}",
            requirement=rid,
            category=kind,
            title=title,
            expected_result=expected,
            evidence=[],
        )
        for i, (kind, title, expected) in enumerate(specs, start=1)
    ]
    return AnalysisResponse(
        run_id=uuid4().hex,
        provider="mock",
        status="illustrative",
        classification="business_requirement",
        scenarios=cases,
        traceability={rid: [case.test_id for case in cases]},
        message="Deterministic mock output. No evidence was retrieved; validate and refine before use.",
    )
