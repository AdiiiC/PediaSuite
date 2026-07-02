from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.core.rbac import Role
from app.core.security import (
    validate_password_strength,
    validate_username,
)


# ---- Auth ----
class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    role: Role
    username: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    # Self-registration is limited to clinical roles; admin cannot self-register.
    role: Literal["doctor", "nurse"] = "doctor"

    @field_validator("username")
    @classmethod
    def _check_username(cls, value: str) -> str:
        validate_username(value)
        return value

    @field_validator("password")
    @classmethod
    def _check_password(cls, value: str) -> str:
        validate_password_strength(value)
        return value


class CurrentUser(BaseModel):
    username: str
    role: Role


# ---- Patients ----
class Patient(BaseModel):
    id: str
    name: str = Field(min_length=1, max_length=120)
    sex: Literal["male", "female", "other"]
    birth_date: date
    mrn: str = Field(min_length=1, max_length=40, description="De-identified record number")

    @property
    def age_months(self) -> int:
        today = date.today()
        return (today.year - self.birth_date.year) * 12 + (today.month - self.birth_date.month)


class PatientCreate(BaseModel):
    """Doctor-provided patient. Use only synthetic / de-identified data."""

    name: str = Field(min_length=1, max_length=120)
    sex: Literal["male", "female", "other"]
    birth_date: date
    mrn: str = Field(min_length=1, max_length=40)

    @field_validator("birth_date")
    @classmethod
    def _not_in_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("birth_date cannot be in the future")
        return value



# ---- Module inference ----
class ModuleRequest(BaseModel):
    patient_id: str = Field(min_length=1, max_length=64)
    # Synthetic feature payload; real modules would accept files/signals.
    features: dict[str, float] = Field(default_factory=dict)
    # Non-numeric inputs (e.g. drug name for dosing).
    options: dict[str, str] = Field(default_factory=dict)


class ModuleResult(BaseModel):
    module: str
    patient_id: str
    label: str
    confidence: float = Field(ge=0.0, le=1.0)
    explanation: str
    severity: Literal["low", "moderate", "high"]
    # Optional uncertainty band shown to clinicians (percentage points).
    confidence_low: float = Field(default=0.0, ge=0.0, le=1.0)
    confidence_high: float = Field(default=1.0, ge=0.0, le=1.0)


class FindingRecord(ModuleResult):
    """A stored finding with the time it was produced (UTC ISO-8601)."""

    recorded_at: str


# ---- Orchestrator ----
class OrchestratorSummary(BaseModel):
    patient_id: str
    headline: str
    findings: list[ModuleResult]
    recommendation: str
    disclaimer: str = (
        "Decision support only. Not a diagnosis. The treating clinician is "
        "responsible for all clinical decisions."
    )
