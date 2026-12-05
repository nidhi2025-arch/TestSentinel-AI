from app.observability.logging import redact


def test_secret_redaction():
    assert "dontshow" not in redact("api_key=dontshow")
    assert "Bearer" not in redact("authorization: Bearer secret-token")
