from __future__ import annotations

from app.core.rbac import Role, role_satisfies
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_roundtrip():
    h = hash_password("Sup3r!Secret")
    assert h != "Sup3r!Secret"
    assert verify_password("Sup3r!Secret", h)
    assert not verify_password("wrong", h)


def test_verify_password_handles_malformed_hash():
    assert verify_password("anything", "not-a-real-hash") is False


def test_jwt_roundtrip():
    token = create_access_token("dr.house", Role.DOCTOR.value)
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "dr.house"
    assert payload["role"] == "doctor"


def test_decode_rejects_tampered_token():
    token = create_access_token("dr.house", Role.DOCTOR.value)
    assert decode_access_token(token + "tamper") is None


def test_role_hierarchy():
    assert role_satisfies(Role.ADMIN, Role.DOCTOR)
    assert role_satisfies(Role.DOCTOR, Role.NURSE)
    assert role_satisfies(Role.DOCTOR, Role.DOCTOR)
    assert not role_satisfies(Role.NURSE, Role.DOCTOR)
