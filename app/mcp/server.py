"""Optional MCP server exposing authenticated, read-only synthetic tools."""

import hashlib
import hmac
import json
from uuid import uuid4

from app.core.config import get_settings
from app.database.db import SessionLocal
from app.database.models import AuditEvent
from app.rag.index import search


def _authorize(caller_id: str, auth_token: str) -> None:
    expected = get_settings().mcp_shared_secret.get_secret_value()
    if not caller_id.strip() or not hmac.compare_digest(auth_token, expected):
        raise PermissionError("MCP authorization failed")


def _audit(caller_id: str, query: str, result_count: int) -> None:
    with SessionLocal.begin() as session:
        session.add(
            AuditEvent(
                event_id=uuid4().hex,
                event_type="mcp_knowledge_search",
                actor=caller_id[:120],
                artifact_hash=hashlib.sha256(query.encode("utf-8")).hexdigest(),
                details=json.dumps({"result_count": result_count, "tool": "search_business_knowledge"}),
            )
        )


def create_server():
    from mcp.server.fastmcp import FastMCP

    server = FastMCP("TestSentinel Synthetic Quality Tools")

    @server.tool()
    def search_business_knowledge(query: str, caller_id: str, auth_token: str) -> list[dict]:
        """Search curated synthetic requirements, API, defect and test knowledge."""
        _authorize(caller_id, auth_token)
        results = [item.__dict__ for item in search(query)]
        _audit(caller_id, query, len(results))
        return results

    return server


if __name__ == "__main__":
    create_server().run()
