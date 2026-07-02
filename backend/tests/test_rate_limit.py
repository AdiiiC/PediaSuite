from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.core.limiter import limiter
from app.main import create_app


@pytest.fixture()
def limited_client():
    """Client with rate limiting active and a fresh limiter storage."""
    limiter.enabled = True
    limiter.reset()
    app = create_app()
    try:
        yield TestClient(app)
    finally:
        limiter.enabled = False
        limiter.reset()


def test_auth_rate_limit_blocks_after_threshold(limited_client):
    # Auth limit is 5/minute. The 6th attempt must be rejected with 429.
    statuses = [
        limited_client.post(
            "/api/auth/login",
            data={"username": "dr.house", "password": "wrong"},
        ).status_code
        for _ in range(6)
    ]
    assert statuses[:5] == [401, 401, 401, 401, 401]
    assert statuses[5] == 429
