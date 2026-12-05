"""Hash-bound approval primitives for generated artifacts."""

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta


def artifact_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def create_approval(content: str, operation: str, secret: str, ttl_minutes: int = 30) -> dict:
    if operation != "execute_tests":
        raise ValueError("Unsupported approval operation")
    digest = artifact_hash(content)
    expires = (datetime.now(UTC) + timedelta(minutes=ttl_minutes)).isoformat()
    nonce = secrets.token_hex(16)
    signature = hmac.new(
        secret.encode(), f"{digest}:{operation}:{expires}:{nonce}".encode(), hashlib.sha256
    ).hexdigest()
    return {
        "artifact_hash": digest,
        "operation": operation,
        "expires_at": expires,
        "nonce": nonce,
        "signature": signature,
    }


def verify_approval(content: str, approval: dict, secret: str) -> bool:
    if approval.get("operation") != "execute_tests" or approval.get("artifact_hash") != artifact_hash(
        content
    ):
        return False
    try:
        expiry = datetime.fromisoformat(approval["expires_at"])
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=UTC)
        if expiry <= datetime.now(UTC):
            return False
        expected = hmac.new(
            secret.encode(),
            f"{approval['artifact_hash']}:{approval['operation']}:{approval['expires_at']}:{approval['nonce']}".encode(),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, approval["signature"])
    except (KeyError, TypeError, ValueError):
        return False
