"""FastAPI application foundation."""

import json
import logging
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI, File, Header, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.errors import AppError
from app.database.db import SessionLocal, check_database, initialize_database, shutdown_database
from app.database.models import ApprovalRecord, AuditEvent, EvaluationRecord, WorkflowEvent
from app.demo_application.banking import BankingError, SyntheticBank
from app.observability.logging import configure_logging
from app.rag.ingestion import ingest_file
from app.rag.retrieval import hybrid_search
from app.schemas.banking import AccountCreate, TransferRequest
from app.schemas.workflow import AnalysisResponse, AnalyzeRequest
from app.security.approval import artifact_hash, create_approval, verify_approval
from app.services.knowledge import retrieve
from app.services.pipeline import execute_design
from app.services.run_store import load_run, save_run

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)
bank = SyntheticBank(defects_enabled=settings.seeded_defects_enabled)


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield
    shutdown_database()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Agentic Generative AI Quality Engineering Accelerator",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid4()))[:128]
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {"code": exc.code, "message": exc.message},
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    errors = [{"location": list(e["loc"]), "message": e["msg"], "type": e["type"]} for e in exc.errors()]
    return JSONResponse(
        status_code=422,
        content={
            "error": {"code": "validation_error", "message": "Request validation failed", "details": errors},
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    logger.exception(
        "unhandled_application_error", extra={"request_id": getattr(request.state, "request_id", None)}
    )
    return JSONResponse(
        status_code=500,
        content={
            "error": {"code": "internal_error", "message": "An internal error occurred"},
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.get("/", tags=["system"])
def root():
    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["system"])
def health():
    return {"status": "healthy", "version": settings.app_version}


@app.get("/ready", tags=["system"])
def ready():
    try:
        check_database()
        return {"status": "ready", "checks": {"database": "ok"}}
    except Exception:
        return JSONResponse(
            status_code=503, content={"status": "not_ready", "checks": {"database": "unavailable"}}
        )


@app.get("/api/v1/system/info", tags=["system"])
def system_info():
    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "llm_provider": settings.llm_provider,
        "test_execution_enabled": settings.enable_test_execution,
        "external_tracing_enabled": settings.enable_external_tracing,
    }


@app.post("/api/v1/analysis", response_model=AnalysisResponse, tags=["workflow"])
def create_analysis(payload: AnalyzeRequest):
    """Run the seven-agent deterministic workflow and persist its output."""
    result = execute_design(payload.requirement)
    response = AnalysisResponse(
        run_id=result["run_id"],
        provider=result["provider"],
        status=result["status"],
        classification=result["classification"],
        scenarios=result["scenarios"],
        traceability={result["run_id"]: [case["test_id"] for case in result["scenarios"]]},
        message="Seven-agent deterministic workflow output; review evidence before use.",
        agent_trace=result.get("agent_trace", []),
    )
    save_run(payload.project_id, payload.requirement, response)
    return response


@app.get("/api/v1/runs/{run_id}", tags=["workflow"])
def get_run(run_id: str):
    result = load_run(run_id)
    if result is None:
        from app.core.errors import AppError

        raise AppError("Workflow run not found", code="not_found", status_code=404)
    return result


@app.post("/api/v1/demo/accounts", tags=["synthetic-banking"])
def create_demo_account(payload: AccountCreate):
    try:
        account = bank.create_account(payload.balance, payload.currency.upper())
        return {
            "account_id": account.account_id,
            "currency": account.currency,
            "balance": str(account.balance),
        }
    except (BankingError, ArithmeticError, ValueError) as exc:
        raise AppError(str(exc), code="invalid_account", status_code=422) from exc


@app.post("/api/v1/demo/transfers", tags=["synthetic-banking"])
def create_demo_transfer(payload: TransferRequest):
    try:
        result = bank.transfer(
            payload.source_account,
            payload.destination_account,
            payload.amount,
            payload.currency.upper(),
            payload.idempotency_key,
        )
        return {
            "transaction_id": result.transaction_id,
            "status": result.status,
            "amount": str(result.amount),
            "currency": result.currency,
            "seeded_defects_enabled": bank.defects_enabled,
        }
    except (BankingError, ArithmeticError, ValueError) as exc:
        raise AppError(str(exc), code="transfer_rejected", status_code=422) from exc


@app.get("/api/v1/knowledge/search", tags=["knowledge"])
def search_knowledge(q: str):
    matches = hybrid_search(q)
    if not matches:
        matches = [item.__dict__ for item in retrieve(q)]
    return {"query": q, "evidence": matches, "sufficient_evidence": bool(matches)}


@app.post("/api/v1/knowledge/documents", tags=["knowledge"])
async def upload_knowledge_document(file: UploadFile = File(...)):  # noqa: B008
    data = await file.read(1_000_001)
    try:
        return ingest_file(file.filename or "document.txt", data)
    except ValueError as exc:
        raise AppError(str(exc), code="invalid_document", status_code=422) from exc


@app.post("/api/v1/workflows", tags=["workflow"])
def start_workflow(payload: AnalyzeRequest):
    def event_sink(agent_name: str, status: str, details: dict):
        run_id = details.get("run_id")
        if run_id:
            with SessionLocal.begin() as session:
                session.add(
                    WorkflowEvent(
                        event_id=uuid4().hex,
                        run_id=run_id,
                        agent_name=agent_name,
                        status=status,
                        details=json.dumps(details, sort_keys=True),
                    )
                )

    result = execute_design(payload.requirement, event_sink=event_sink)
    response = AnalysisResponse(
        run_id=result["run_id"],
        provider="mock",
        status=result["status"],
        classification=result["classification"],
        scenarios=result["scenarios"],
        traceability={result["run_id"]: [case["test_id"] for case in result["scenarios"]]},
        message="Deterministic workflow output; review citations and structured test specifications.",
        agent_trace=result.get("agent_trace", []),
    )
    save_run(payload.project_id, payload.requirement, response)
    result["traceability"] = response.traceability
    result["artifact_hash"] = artifact_hash(json.dumps(result["artifact"], sort_keys=True))
    with SessionLocal.begin() as session:
        session.add(
            EvaluationRecord(
                evaluation_id=uuid4().hex, run_id=result["run_id"], metrics_json=json.dumps(result["metrics"])
            )
        )
    return result


@app.get("/api/v1/workflows/{run_id}/events", tags=["workflow"])
def get_workflow_events(run_id: str):
    with SessionLocal() as session:
        rows = (
            session.query(WorkflowEvent)
            .filter_by(run_id=run_id)
            .order_by(WorkflowEvent.created_at.asc())
            .all()
        )
        return [
            {
                "event_id": row.event_id,
                "run_id": row.run_id,
                "agent_name": row.agent_name,
                "status": row.status,
                "details": json.loads(row.details),
                "created_at": row.created_at.isoformat(),
            }
            for row in rows
        ]


@app.get("/api/v1/evaluations", tags=["evaluation"])
def list_evaluations():
    with SessionLocal() as session:
        rows = session.query(EvaluationRecord).order_by(EvaluationRecord.created_at.desc()).limit(100).all()
        return [
            {
                "evaluation_id": row.evaluation_id,
                "run_id": row.run_id,
                "metrics": json.loads(row.metrics_json),
                "created_at": row.created_at.isoformat(),
            }
            for row in rows
        ]


@app.post("/api/v1/evaluations/benchmark", tags=["evaluation"])
def run_benchmark():
    cases = [
        "Transfers require active accounts, matching currency and idempotency.",
        "Authentication must protect sensitive payment details and permissions.",
        "Daily transfer limits must reject values above the documented boundary.",
    ]
    results = []
    with SessionLocal.begin() as session:
        for requirement in cases:
            result = execute_design(requirement)
            evaluation_id = uuid4().hex
            session.add(
                EvaluationRecord(
                    evaluation_id=evaluation_id,
                    run_id=result["run_id"],
                    metrics_json=json.dumps({"case": requirement, **result["metrics"]}),
                )
            )
            results.append(
                {"evaluation_id": evaluation_id, "run_id": result["run_id"], "metrics": result["metrics"]}
            )
    return {"cases": len(results), "results": results}


@app.post("/api/v1/approvals", tags=["approval"])
def submit_approval(payload: dict, reviewer_identity: str = Header(default="", alias="X-Reviewer-ID")):
    required = {"artifact": dict, "reviewer": str, "decision": str}
    if any(not isinstance(payload.get(key), typ) for key, typ in required.items()):
        raise AppError("Invalid approval payload", code="invalid_approval", status_code=422)
    decision = payload["decision"].lower()
    if (
        decision not in {"approve", "reject"}
        or not payload["reviewer"].strip()
        or reviewer_identity.strip() != payload["reviewer"].strip()
    ):
        raise AppError(
            "Decision must be approve/reject and X-Reviewer-ID must match reviewer",
            code="invalid_approval",
            status_code=422,
        )
    content = json.dumps(payload["artifact"], sort_keys=True)
    digest = artifact_hash(content)
    token = create_approval(content, "execute_tests", settings.approval_secret.get_secret_value())
    approval_id = uuid4().hex
    expiry = datetime.fromisoformat(token["expires_at"])
    with SessionLocal.begin() as session:
        session.add(
            ApprovalRecord(
                approval_id=approval_id,
                artifact_hash=digest,
                operation="execute_tests",
                reviewer=payload["reviewer"],
                decision=decision,
                expires_at=expiry,
                signature=token["signature"],
                nonce=token["nonce"],
            )
        )
        session.add(
            AuditEvent(
                event_id=uuid4().hex,
                event_type="approval_" + decision,
                actor=payload["reviewer"],
                artifact_hash=digest,
                details=json.dumps(
                    {"approval_id": approval_id, "expiry": token["expires_at"], "nonce": token["nonce"]}
                ),
            )
        )
    token["approval_id"] = approval_id
    token["decision"] = decision
    return token


@app.post("/api/v1/approvals/{approval_id}/consume", tags=["approval"])
def consume_approval(
    approval_id: str, payload: dict, reviewer_identity: str = Header(default="", alias="X-Reviewer-ID")
):
    if not isinstance(payload.get("artifact"), dict) or not reviewer_identity.strip():
        raise AppError("Artifact and X-Reviewer-ID are required", code="invalid_approval", status_code=422)
    content = json.dumps(payload["artifact"], sort_keys=True)
    digest = artifact_hash(content)
    with SessionLocal.begin() as session:
        approval = session.get(ApprovalRecord, approval_id)
        if approval is None or approval.reviewer != reviewer_identity.strip():
            raise AppError("Approval not found", code="not_found", status_code=404)
        if approval.decision != "approve" or approval.used_at is not None:
            raise AppError("Approval is not consumable", code="approval_rejected", status_code=409)
        approval_payload = {
            "artifact_hash": approval.artifact_hash,
            "operation": approval.operation,
            "expires_at": approval.expires_at.isoformat(),
            "signature": approval.signature,
            "nonce": approval.nonce,
        }
        if digest != approval.artifact_hash or not verify_approval(
            content, approval_payload, settings.approval_secret.get_secret_value()
        ):
            raise AppError("Approval does not match artifact", code="approval_rejected", status_code=409)
        approval.used_at = datetime.now(UTC)
        session.add(
            AuditEvent(
                event_id=uuid4().hex,
                event_type="approval_consumed",
                actor=reviewer_identity.strip(),
                artifact_hash=digest,
                details=json.dumps({"approval_id": approval_id, "execution": "not_started"}),
            )
        )
    return {"approval_id": approval_id, "status": "consumed", "execution": "disabled"}


@app.get("/api/v1/audit", tags=["audit"])
def list_audit():
    with SessionLocal() as session:
        rows = session.query(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(200).all()
        return [
            {
                "event_id": row.event_id,
                "event_type": row.event_type,
                "actor": row.actor,
                "artifact_hash": row.artifact_hash,
                "details": json.loads(row.details),
                "created_at": row.created_at.isoformat(),
            }
            for row in rows
        ]


@app.get("/api/v1/reports/{run_id}", tags=["reports"])
def get_report(run_id: str):
    run = load_run(run_id)
    if not run:
        raise AppError("Workflow run not found", code="not_found", status_code=404)
    with SessionLocal() as session:
        evaluation = session.query(EvaluationRecord).filter_by(run_id=run_id).first()
    return {"run": run, "evaluation": json.loads(evaluation.metrics_json) if evaluation else None}
