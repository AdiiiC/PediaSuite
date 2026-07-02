from __future__ import annotations

from datetime import date
from itertools import count

from app.models.schemas import Patient, PatientCreate


class PatientStore:
    """In-memory, FHIR-lite patient store seeded with synthetic records."""

    def __init__(self) -> None:
        self._patients: dict[str, Patient] = {
            p.id: p
            for p in [
                Patient(
                    id="p-001",
                    name="Ava Thompson",
                    sex="female",
                    birth_date=date(2024, 3, 14),
                    mrn="SYN-0001",
                ),
                Patient(
                    id="p-002",
                    name="Liam Carter",
                    sex="male",
                    birth_date=date(2019, 11, 2),
                    mrn="SYN-0002",
                ),
                Patient(
                    id="p-003",
                    name="Noah Patel",
                    sex="male",
                    birth_date=date(2023, 6, 28),
                    mrn="SYN-0003",
                ),
            ]
        }
        # Sequence for doctor-created patient ids, continuing past the seeds.
        self._seq = count(start=100)

    def list(self) -> list[Patient]:
        return list(self._patients.values())

    def get(self, patient_id: str) -> Patient | None:
        return self._patients.get(patient_id)

    def add(self, data: PatientCreate) -> Patient:
        """Create a patient record from doctor-provided data."""
        patient_id = f"p-{next(self._seq):03d}"
        patient = Patient(id=patient_id, **data.model_dump())
        self._patients[patient_id] = patient
        return patient


patient_store = PatientStore()
