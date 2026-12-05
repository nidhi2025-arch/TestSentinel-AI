"""Persistence operations for demo workflow runs."""

import json

from app.database.db import SessionLocal
from app.database.models import WorkflowRun
from app.schemas.workflow import AnalysisResponse


def save_run(project_id: str, requirement: str, response: AnalysisResponse) -> None:
    with SessionLocal.begin() as session:
        session.add(
            WorkflowRun(
                run_id=response.run_id,
                project_id=project_id,
                status=response.status,
                provider=response.provider,
                request_text=requirement,
                response_json=response.model_dump_json(),
            )
        )


def load_run(run_id: str) -> dict | None:
    with SessionLocal() as session:
        item = session.get(WorkflowRun, run_id)
        if item is None:
            return None
        return {
            "run_id": item.run_id,
            "project_id": item.project_id,
            "status": item.status,
            "provider": item.provider,
            "response": json.loads(item.response_json),
            "created_at": item.created_at.isoformat(),
        }
