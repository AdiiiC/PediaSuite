from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.core.limiter import limiter
from app.main import create_app

# Disable rate limiting for the functional test suite; a dedicated test
# exercises the limiter explicitly.
limiter.enabled = False


@pytest.fixture()
def client() -> TestClient:
    return TestClient(create_app())


def login(client: TestClient, username: str, password: str):
    return client.post(
        "/api/auth/login",
        data={"username": username, "password": password},
    )


@pytest.fixture()
def doctor_token(client: TestClient) -> str:
    resp = login(client, "dr.house", "Diagnosis!2026")
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture()
def nurse_token(client: TestClient) -> str:
    resp = login(client, "nurse.joy", "CarePlan!2026")
    assert resp.status_code == 200
    return resp.json()["access_token"]


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}
