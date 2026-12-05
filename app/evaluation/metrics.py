"""Transparent deterministic quality metrics for workflow artifacts."""


def evaluate(scenarios: list[dict], valid_requirement_ids: set[str], valid_evidence_ids: set[str]) -> dict:
    ids = [item.get("test_id") for item in scenarios]
    covered = {item.get("requirement") for item in scenarios} & valid_requirement_ids
    citations = [citation for item in scenarios for citation in item.get("evidence", [])]
    return {
        "scenario_count": len(scenarios),
        "duplicate_test_ids": len(ids) - len(set(ids)),
        "requirement_coverage": len(covered) / len(valid_requirement_ids) if valid_requirement_ids else None,
        "citation_validity": sum(c in valid_evidence_ids for c in citations) / len(citations)
        if citations
        else None,
        "unsupported_citation_count": sum(c not in valid_evidence_ids for c in citations),
    }
