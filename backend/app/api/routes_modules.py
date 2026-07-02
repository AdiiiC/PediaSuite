from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.api.deps import require_role
from app.core.audit import audit
from app.core.rbac import Role
from app.models.schemas import (
    FindingRecord,
    ModuleRequest,
    ModuleResult,
    OrchestratorSummary,
)
from app.services import modules as module_service
from app.services.findings_store import findings_store
from app.services.orchestrator import summarize
from app.services.patient_store import patient_store

router = APIRouter(prefix="/api/modules", tags=["modules"])

# Max upload size (bytes) to bound memory use on file inference.
_MAX_UPLOAD = 8 * 1024 * 1024

# Which feature each file-based module expects the derived score under.
_FILE_FEATURE = {
    "pneumonia": "opacity_score",
    "bone_age": "growth_index",
    "rop": "rop_score",
    "eeg_seizure": "seizure_prob",
    "cry": "distress",
}


@router.get("", response_model=list[str])
def list_modules(
    user=Depends(require_role(Role.NURSE)),
) -> list[str]:
    return list(module_service.SUPPORTED_MODULES)


@router.post("/{module}/infer", response_model=ModuleResult)
def infer(
    module: str,
    req: ModuleRequest,
    user=Depends(require_role(Role.DOCTOR)),
) -> ModuleResult:
    if patient_store.get(req.patient_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found"
        )
    try:
        result = module_service.run_module(module, req)
    except KeyError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown module '{module}'",
        )
    findings_store.add(result)
    audit("module.infer", actor=user.username, target=f"{module}:{req.patient_id}")
    return result


@router.post("/{module}/infer-file", response_model=ModuleResult)
async def infer_file(
    module: str,
    patient_id: str,
    file: UploadFile = File(...),
    user=Depends(require_role(Role.DOCTOR)),
) -> ModuleResult:
    if module not in _FILE_FEATURE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Module '{module}' does not accept file uploads",
        )
    if patient_store.get(patient_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found"
        )
    data = await file.read(_MAX_UPLOAD + 1)
    if len(data) > _MAX_UPLOAD:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large (max 8 MB)",
        )
    score = module_service.score_from_bytes(data)
    req = ModuleRequest(
        patient_id=patient_id, features={_FILE_FEATURE[module]: score}
    )
    result = module_service.run_module(module, req)
    findings_store.add(result)
    audit("module.infer_file", actor=user.username, target=f"{module}:{patient_id}")
    return result


@router.post("/summary", response_model=OrchestratorSummary)
def summary(
    findings: list[ModuleResult],
    user=Depends(require_role(Role.DOCTOR)),
) -> OrchestratorSummary:
    patient_ids = {f.patient_id for f in findings}
    if len(patient_ids) > 1:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="All findings must belong to the same patient",
        )
    patient_id = next(iter(patient_ids), "")
    return summarize(patient_id, findings)


@router.get("/history/{patient_id}", response_model=list[FindingRecord])
def history(
    patient_id: str,
    user=Depends(require_role(Role.NURSE)),
) -> list[FindingRecord]:
    if patient_store.get(patient_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found"
        )
    return findings_store.history(patient_id)

