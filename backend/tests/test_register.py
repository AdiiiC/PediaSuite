from __future__ import annotations

from tests.conftest import auth


def test_register_creates_doctor_and_returns_token(client):
    resp = client.post(
        "/api/auth/register",
        json={"username": "dr.newman", "password": "StrongPass!23", "role": "doctor"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["role"] == "doctor"
    assert body["username"] == "dr.newman"
    # The new account can immediately access protected resources.
    me = client.get("/api/patients", headers=auth(body["access_token"]))
    assert me.status_code == 200


def test_register_can_then_login(client):
    client.post(
        "/api/auth/register",
        json={"username": "dr.grey", "password": "Anatomy!2026", "role": "doctor"},
    )
    resp = client.post(
        "/api/auth/login",
        data={"username": "dr.grey", "password": "Anatomy!2026"},
    )
    assert resp.status_code == 200


def test_register_duplicate_username_conflicts(client):
    resp = client.post(
        "/api/auth/register",
        json={"username": "dr.house", "password": "StrongPass!23"},
    )
    assert resp.status_code == 409


def test_register_rejects_weak_password(client):
    resp = client.post(
        "/api/auth/register",
        json={"username": "dr.weak", "password": "weak"},
    )
    assert resp.status_code == 422


def test_register_rejects_bad_username(client):
    resp = client.post(
        "/api/auth/register",
        json={"username": "a b!", "password": "StrongPass!23"},
    )
    assert resp.status_code == 422


def test_register_cannot_create_admin(client):
    resp = client.post(
        "/api/auth/register",
        json={"username": "dr.sneaky", "password": "StrongPass!23", "role": "admin"},
    )
    assert resp.status_code == 422
