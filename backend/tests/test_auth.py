from __future__ import annotations

from tests.conftest import auth, login


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_security_headers_present(client):
    resp = client.get("/health")
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in resp.headers


def test_login_success(client):
    resp = login(client, "dr.house", "Diagnosis!2026")
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["role"] == "doctor"


def test_login_wrong_password(client):
    resp = login(client, "dr.house", "nope")
    assert resp.status_code == 401


def test_login_unknown_user(client):
    resp = login(client, "ghost", "whatever")
    assert resp.status_code == 401


def test_protected_route_requires_token(client):
    assert client.get("/api/patients").status_code == 401


def test_invalid_token_rejected(client):
    resp = client.get("/api/patients", headers=auth("garbage.token.value"))
    assert resp.status_code == 401
