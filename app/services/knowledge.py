"""Small deterministic local retrieval over curated synthetic knowledge documents."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    source: str
    text: str
    score: float


DOCUMENTS = [
    (
        "REQ-PAY-001",
        "requirements/payment_rules.md",
        (
            "Transfers must use active accounts, positive amounts, matching currency, sufficient balance, "
            "idempotency keys, and the daily limit of 5000.00."
        ),
    ),
    (
        "API-PAY-001",
        "api_specs/transfers.md",
        (
            "POST /transfers requires source_account, destination_account, amount, currency, "
            "and Idempotency-Key. Success returns completed transaction metadata."
        ),
    ),
    (
        "DEF-PAY-001",
        "historical_defects/duplicate_transfer.md",
        (
            "Historical synthetic defect: repeated transfer requests with one idempotency key "
            "were charged twice."
        ),
    ),
    (
        "TEST-PAY-001",
        "historical_tests/transfer_cases.md",
        (
            "Regression: submit the same transfer twice and verify a single debit and stable "
            "transaction identifier."
        ),
    ),
]


def retrieve(query: str, limit: int = 4) -> list[Evidence]:
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    found = []
    for doc_id, source, content in DOCUMENTS:
        words = set(re.findall(r"[a-z0-9]+", f"{doc_id} {content}".lower()))
        common = len(terms & words)
        if common:
            score = common / max(len(terms), 1)
            found.append(Evidence(doc_id, source, content, round(score, 3)))
    return sorted(found, key=lambda item: item.score, reverse=True)[:limit]
