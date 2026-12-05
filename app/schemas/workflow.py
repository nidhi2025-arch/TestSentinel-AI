"""Typed contracts for the deterministic MVP workflow."""

from typing import Literal

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    requirement: str = Field(min_length=10, max_length=12000)
    project_id: str = Field(default="demo", min_length=1, max_length=80)


class TestScenario(BaseModel):
    test_id: str
    requirement: str
    category: Literal["positive", "negative", "boundary", "security"]
    title: str
    expected_result: str
    evidence: list[str] = Field(default_factory=list)


class AnalysisResponse(BaseModel):
    run_id: str
    provider: str
    status: str
    classification: str
    scenarios: list[TestScenario]
    traceability: dict[str, list[str]]
    message: str
    agent_trace: list[str] = Field(default_factory=list)
