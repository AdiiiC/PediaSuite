from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import CurrentUserDep, require_role
from app.core.audit import audit
from app.core.rbac import Role
from app.models.schemas import Patient, PatientCreate
from app.services.patient_store import patient_store

router = APIRouter(prefix="/api/patients", tags=["patients"])


@router.get("", response_model=list[Patient])
def list_patients(user: CurrentUserDep) -> list[Patient]:
    return patient_store.list()


@router.post("", response_model=Patient, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: PatientCreate,
    user=Depends(require_role(Role.DOCTOR)),
) -> Patient:
    """Add a doctor-provided patient (synthetic / de-identified data only)."""
    patient = patient_store.add(payload)
    audit("patient.create", actor=user.username, target=patient.id)
    return patient


@router.get("/{patient_id}", response_model=Patient)
def get_patient(patient_id: str, user: CurrentUserDep) -> Patient:
    patient = patient_store.get(patient_id)
    if patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found"
        )
    return patient
