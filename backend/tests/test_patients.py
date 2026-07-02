from __future__ import annotations

from tests.conftest import auth


def test_list_patients(client, doctor_token):
    resp = client.get("/api/patients", headers=auth(doctor_token))
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_get_patient(client, doctor_token):
    resp = client.get("/api/patients/p-001", headers=auth(doctor_token))
    assert resp.status_code == 200
    assert resp.json()["id"] == "p-001"


def test_get_missing_patient(client, doctor_token):
    resp = client.get("/api/patients/does-not-exist", headers=auth(doctor_token))
    assert resp.status_code == 404


def test_nurse_can_list_patients(client, nurse_token):
    resp = client.get("/api/patients", headers=auth(nurse_token))
    assert resp.status_code == 200


def test_doctor_can_create_patient(client, doctor_token):
    resp = client.post(
        "/api/patients",
        headers=auth(doctor_token),
        json={
            "name": "Mia Synthetic",
            "sex": "female",
            "birth_date": "2022-01-10",
            "mrn": "SYN-9001",
        },
    )
    assert resp.status_code == 201
    created = resp.json()
    assert created["id"].startswith("p-")
    # The created patient is retrievable.
    got = client.get(f"/api/patients/{created['id']}", headers=auth(doctor_token))
    assert got.status_code == 200
    assert got.json()["name"] == "Mia Synthetic"


def test_nurse_cannot_create_patient(client, nurse_token):
    resp = client.post(
        "/api/patients",
        headers=auth(nurse_token),
        json={
            "name": "X",
            "sex": "male",
            "birth_date": "2022-01-10",
            "mrn": "SYN-9002",
        },
    )
    assert resp.status_code == 403


def test_create_patient_rejects_future_birth_date(client, doctor_token):
    resp = client.post(
        "/api/patients",
        headers=auth(doctor_token),
        json={
            "name": "Future Kid",
            "sex": "other",
            "birth_date": "2999-01-01",
            "mrn": "SYN-9003",
        },
    )
    assert resp.status_code == 422

