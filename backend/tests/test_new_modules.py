from __future__ import annotations

import io

from tests.conftest import auth


def infer(client, token, module, body):
    return client.post(f"/api/modules/{module}/infer", headers=auth(token), json=body)


def test_module_list_includes_all_tools(client, nurse_token):
    mods = client.get("/api/modules", headers=auth(nurse_token)).json()
    for expected in (
        "growth",
        "vaccine",
        "dosing",
        "jaundice",
        "bone_age",
        "pneumonia",
        "sepsis",
        "eeg_seizure",
        "cry",
        "rop",
    ):
        assert expected in mods


def test_growth_percentile(client, doctor_token):
    r = infer(client, doctor_token, "growth", {"patient_id": "p-001", "features": {"weight_kg": 6.0}})
    assert r.status_code == 200
    body = r.json()
    assert "percentile" in body["label"]
    assert 0.0 <= body["confidence_low"] <= body["confidence_high"] <= 1.0


def test_vaccine_schedule(client, doctor_token):
    r = infer(client, doctor_token, "vaccine", {"patient_id": "p-002"})
    assert r.status_code == 200
    assert r.json()["module"] == "vaccine"


def test_dosing_caps_at_adult_max(client, doctor_token):
    r = infer(
        client,
        doctor_token,
        "dosing",
        {"patient_id": "p-001", "features": {"weight_kg": 200}, "options": {"drug": "paracetamol"}},
    )
    assert r.status_code == 200
    assert "1000 mg" in r.json()["label"]


def test_dosing_unknown_drug(client, doctor_token):
    r = infer(
        client,
        doctor_token,
        "dosing",
        {"patient_id": "p-001", "features": {"weight_kg": 10}, "options": {"drug": "unobtainium"}},
    )
    assert r.status_code == 200
    assert "Unknown drug" in r.json()["label"]


def test_jaundice_high_risk(client, doctor_token):
    r = infer(
        client,
        doctor_token,
        "jaundice",
        {"patient_id": "p-001", "features": {"age_hours": 48, "tsb_mg_dl": 18}},
    )
    assert r.status_code == 200
    assert r.json()["severity"] == "high"


def test_eeg_seizure_detected(client, doctor_token):
    r = infer(
        client,
        doctor_token,
        "eeg_seizure",
        {"patient_id": "p-001", "features": {"seizure_prob": 0.9}},
    )
    assert r.json()["severity"] == "high"


def test_infer_records_history(client, doctor_token, nurse_token):
    infer(client, doctor_token, "growth", {"patient_id": "p-003", "features": {"weight_kg": 7}})
    hist = client.get("/api/modules/history/p-003", headers=auth(nurse_token))
    assert hist.status_code == 200
    items = hist.json()
    assert len(items) >= 1
    assert "recorded_at" in items[-1]


def test_history_unknown_patient(client, nurse_token):
    r = client.get("/api/modules/history/ghost", headers=auth(nurse_token))
    assert r.status_code == 404


def test_infer_file_pneumonia(client, doctor_token):
    file = io.BytesIO(b"\x89PNG synthetic image bytes" * 10)
    r = client.post(
        "/api/modules/pneumonia/infer-file",
        headers=auth(doctor_token),
        params={"patient_id": "p-001"},
        files={"file": ("scan.png", file, "image/png")},
    )
    assert r.status_code == 200
    assert r.json()["module"] == "pneumonia"


def test_infer_file_rejects_non_file_module(client, doctor_token):
    file = io.BytesIO(b"data")
    r = client.post(
        "/api/modules/growth/infer-file",
        headers=auth(doctor_token),
        params={"patient_id": "p-001"},
        files={"file": ("x.bin", file, "application/octet-stream")},
    )
    assert r.status_code == 400
