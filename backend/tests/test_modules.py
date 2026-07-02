from __future__ import annotations

from tests.conftest import auth


def test_list_modules_nurse_allowed(client, nurse_token):
    resp = client.get("/api/modules", headers=auth(nurse_token))
    assert resp.status_code == 200
    assert "bone_age" in resp.json()


def test_infer_requires_doctor_role(client, nurse_token):
    resp = client.post(
        "/api/modules/bone_age/infer",
        headers=auth(nurse_token),
        json={"patient_id": "p-001", "features": {"growth_index": 0.5}},
    )
    assert resp.status_code == 403


def test_bone_age_inference(client, doctor_token):
    resp = client.post(
        "/api/modules/bone_age/infer",
        headers=auth(doctor_token),
        json={"patient_id": "p-001", "features": {"growth_index": 0.8}},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["module"] == "bone_age"
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["severity"] in {"low", "moderate", "high"}


def test_infer_unknown_module(client, doctor_token):
    resp = client.post(
        "/api/modules/unknown/infer",
        headers=auth(doctor_token),
        json={"patient_id": "p-001", "features": {}},
    )
    assert resp.status_code == 404


def test_infer_unknown_patient(client, doctor_token):
    resp = client.post(
        "/api/modules/bone_age/infer",
        headers=auth(doctor_token),
        json={"patient_id": "ghost", "features": {}},
    )
    assert resp.status_code == 404


def test_infer_rejects_out_of_range_feature(client, doctor_token):
    # confidence must stay within [0,1] regardless of extreme inputs
    resp = client.post(
        "/api/modules/sepsis/infer",
        headers=auth(doctor_token),
        json={"patient_id": "p-002", "features": {"risk_score": 999.0}},
    )
    assert resp.status_code == 200
    assert resp.json()["confidence"] <= 1.0


def test_summary_ranks_high_severity_first(client, doctor_token):
    findings = [
        {
            "module": "bone_age",
            "patient_id": "p-001",
            "label": "low thing",
            "confidence": 0.6,
            "explanation": "x",
            "severity": "low",
        },
        {
            "module": "sepsis",
            "patient_id": "p-001",
            "label": "high risk",
            "confidence": 0.9,
            "explanation": "y",
            "severity": "high",
        },
    ]
    resp = client.post(
        "/api/modules/summary", headers=auth(doctor_token), json=findings
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["findings"][0]["severity"] == "high"
    assert "disclaimer" in body


def test_summary_rejects_mixed_patients(client, doctor_token):
    findings = [
        {
            "module": "bone_age",
            "patient_id": "p-001",
            "label": "a",
            "confidence": 0.6,
            "explanation": "x",
            "severity": "low",
        },
        {
            "module": "sepsis",
            "patient_id": "p-002",
            "label": "b",
            "confidence": 0.6,
            "explanation": "y",
            "severity": "low",
        },
    ]
    resp = client.post(
        "/api/modules/summary", headers=auth(doctor_token), json=findings
    )
    assert resp.status_code == 422
