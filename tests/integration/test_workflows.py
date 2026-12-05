from fastapi.testclient import TestClient

from app.main import app


def test_workflow_and_persistence():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/workflows", json={"requirement": "Transfers require active accounts and idempotency."}
        )
        assert response.status_code == 200
        result = response.json()
        assert result["scenarios"]
        assert result["traceability"]
        assert result["artifact"]["format"] == "testsentinel.test-spec.v1"
        report = client.get(f"/api/v1/reports/{result['run_id']}")
        assert report.status_code == 200
        assert report.json()["evaluation"] is not None


def test_approval_audit_and_execution_remains_disabled():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/approvals",
            json={"artifact": {"tests": []}, "reviewer": "QE", "decision": "approve"},
            headers={"X-Reviewer-ID": "QE"},
        )
        assert response.status_code == 200
        assert response.json()["decision"] == "approve"
        assert client.get("/api/v1/audit").json()


def test_approval_requires_identity_and_is_single_use():
    with TestClient(app) as client:
        payload = {"artifact": {"tests": ["safe"]}, "reviewer": "QE", "decision": "approve"}
        assert client.post("/api/v1/approvals", json=payload).status_code == 422
        response = client.post("/api/v1/approvals", json=payload, headers={"X-Reviewer-ID": "QE"})
        approval = response.json()
        consume = client.post(
            f"/api/v1/approvals/{approval['approval_id']}/consume",
            json={"artifact": payload["artifact"]},
            headers={"X-Reviewer-ID": "QE"},
        )
        assert consume.status_code == 200
        replay = client.post(
            f"/api/v1/approvals/{approval['approval_id']}/consume",
            json={"artifact": payload["artifact"]},
            headers={"X-Reviewer-ID": "QE"},
        )
        assert replay.status_code == 409


def test_invalid_workflow_request_and_missing_report():
    with TestClient(app) as client:
        assert client.post("/api/v1/workflows", json={"requirement": "short"}).status_code == 422
        assert client.get("/api/v1/reports/not-real").status_code == 404


def test_seven_agent_trace_and_benchmark():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/workflows", json={"requirement": "Transfers require active accounts and idempotency."}
        )
        assert response.status_code == 200
        body = response.json()
        assert len(body["agent_trace"]) == 7
        assert len(client.get(f"/api/v1/workflows/{body['run_id']}/events").json()) == 7
        benchmark = client.post("/api/v1/evaluations/benchmark")
        assert benchmark.status_code == 200
        assert benchmark.json()["cases"] == 3
