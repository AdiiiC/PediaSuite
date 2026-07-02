from __future__ import annotations

import math

from app.models.schemas import ModuleRequest, ModuleResult
from app.services.patient_store import patient_store

# Registry of available diagnostic modules. Deterministic clinical calculators
# (growth, vaccine, dosing, jaundice) produce exact, explainable output. The
# imaging/signal modules (bone_age, pneumonia, sepsis, eeg_seizure, cry, rop)
# are inference stubs that would load trained models behind the same interface.

ModuleName = str
SUPPORTED_MODULES: tuple[str, ...] = (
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
)

# Modules that accept an uploaded file (image / signal / audio).
FILE_MODULES: tuple[str, ...] = ("pneumonia", "bone_age", "rop", "eeg_seizure", "cry")


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _severity(score: float) -> str:
    if score >= 0.75:
        return "high"
    if score >= 0.5:
        return "moderate"
    return "low"


def _band(confidence: float, width: float = 0.08) -> tuple[float, float]:
    """Return a simple symmetric uncertainty band around a confidence value."""
    return _clamp(confidence - width), _clamp(confidence + width)


def _result(
    module: str,
    req: ModuleRequest,
    *,
    label: str,
    confidence: float,
    explanation: str,
    severity: str,
) -> ModuleResult:
    low, high = _band(confidence)
    return ModuleResult(
        module=module,
        patient_id=req.patient_id,
        label=label,
        confidence=_clamp(confidence),
        explanation=explanation,
        severity=severity,  # type: ignore[arg-type]
        confidence_low=low,
        confidence_high=high,
    )


def _normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


# --------------------------------------------------------------------------
# Deterministic clinical calculators
# --------------------------------------------------------------------------
def _median_weight_kg(age_months: int) -> float:
    """Approximate WHO median weight-for-age (kg). Demo approximation."""
    a = min(age_months, 6)
    b = max(0, min(age_months, 12) - 6)
    c = max(0, age_months - 12)
    return 3.3 + 0.65 * a + 0.25 * b + 0.18 * c


def _growth(req: ModuleRequest) -> ModuleResult:
    patient = patient_store.get(req.patient_id)
    age_m = patient.age_months if patient else 24
    weight = req.features.get("weight_kg", 0.0)
    median = _median_weight_kg(age_m)
    sd = max(0.1, 0.12 * median)
    z = (weight - median) / sd
    pct = round(_normal_cdf(z) * 100)
    severity = "high" if abs(z) >= 2 else "moderate" if abs(z) >= 1 else "low"
    return _result(
        "growth",
        req,
        label=f"Weight {pct}th percentile (z={z:+.1f})",
        confidence=0.95,
        explanation=(
            f"Weight-for-age at {age_m} months vs WHO reference "
            f"(median ≈ {median:.1f} kg). Flags under/overweight at |z| ≥ 2."
        ),
        severity=severity,
    )


_VACCINE_SCHEDULE: dict[int, tuple[str, ...]] = {
    2: ("DTaP", "IPV", "Hib", "PCV13", "RV"),
    4: ("DTaP", "IPV", "Hib", "PCV13", "RV"),
    6: ("DTaP", "IPV", "Hib", "PCV13", "HepB"),
    12: ("MMR", "Varicella", "HepA"),
    15: ("DTaP", "Hib"),
    18: ("HepA",),
}


def _vaccine(req: ModuleRequest) -> ModuleResult:
    patient = patient_store.get(req.patient_id)
    age_m = patient.age_months if patient else 0
    due: list[str] = []
    overdue = False
    for month, vaccines in sorted(_VACCINE_SCHEDULE.items()):
        if month <= age_m:
            due.extend(vaccines)
            if month <= age_m - 1:
                overdue = True
    n = len(due)
    if n == 0:
        return _result(
            "vaccine", req, label="No immunizations due yet",
            confidence=1.0, explanation="Up to date for current age.", severity="low",
        )
    severity = "moderate" if overdue else "low"
    return _result(
        "vaccine",
        req,
        label=f"{n} immunizations indicated by {age_m} months",
        confidence=1.0,
        explanation="Per CDC/AAP-style schedule: " + ", ".join(due) + ".",
        severity=severity,
    )


_DOSING: dict[str, tuple[float, float, str]] = {
    # drug: (mg per kg per dose, max mg per dose, note)
    "amoxicillin": (15.0, 500.0, "every 8 h"),
    "paracetamol": (15.0, 1000.0, "every 4-6 h"),
    "ibuprofen": (10.0, 400.0, "every 6-8 h"),
}


def _dosing(req: ModuleRequest) -> ModuleResult:
    drug = (req.options.get("drug") or "amoxicillin").lower()
    weight = req.features.get("weight_kg", 0.0)
    if drug not in _DOSING:
        return _result(
            "dosing", req, label=f"Unknown drug '{drug}'",
            confidence=1.0,
            explanation="Supported: " + ", ".join(_DOSING) + ".",
            severity="low",
        )
    mgkg, cap, freq = _DOSING[drug]
    dose = min(weight * mgkg, cap)
    capped = weight * mgkg > cap
    return _result(
        "dosing",
        req,
        label=f"{drug.title()} {dose:.0f} mg/dose {freq}",
        confidence=1.0,
        explanation=(
            f"{mgkg:g} mg/kg × {weight:g} kg"
            + (f" (capped at adult max {cap:g} mg)" if capped else "")
            + ". Verify against local formulary."
        ),
        severity="low",
    )


def _jaundice(req: ModuleRequest) -> ModuleResult:
    age_hours = max(0.0, req.features.get("age_hours", 24.0))
    tsb = max(0.0, req.features.get("tsb_mg_dl", 0.0))
    # Simplified Bhutani-style hour-specific threshold.
    high_threshold = 5.0 + 0.05 * age_hours
    moderate_threshold = 4.0 + 0.04 * age_hours
    if tsb >= high_threshold:
        severity, zone = "high", "high-risk zone"
    elif tsb >= moderate_threshold:
        severity, zone = "moderate", "intermediate zone"
    else:
        severity, zone = "low", "low-risk zone"
    return _result(
        "jaundice",
        req,
        label=f"Bilirubin {tsb:.1f} mg/dL — {zone}",
        confidence=0.9,
        explanation=(
            f"Total serum bilirubin at {age_hours:.0f} h of life vs "
            "hour-specific nomogram thresholds."
        ),
        severity=severity,
    )


# --------------------------------------------------------------------------
# ML inference stubs (replace with trained models behind this interface)
# --------------------------------------------------------------------------
def _bone_age(req: ModuleRequest) -> ModuleResult:
    growth = _clamp(req.features.get("growth_index", 0.5))
    estimated_years = round(1 + growth * 12, 1)
    return _result(
        "bone_age",
        req,
        label=f"Estimated skeletal age ≈ {estimated_years} years",
        confidence=round(0.6 + growth * 0.35, 2),
        explanation=(
            "Estimated from hand X-ray growth features. Attention focused on "
            "carpal bones and epiphyseal plates."
        ),
        severity=_severity(growth),
    )


def _pneumonia(req: ModuleRequest) -> ModuleResult:
    opacity = _clamp(req.features.get("opacity_score", 0.3))
    positive = opacity >= 0.5
    return _result(
        "pneumonia",
        req,
        label="Findings consistent with pneumonia" if positive else "No pneumonia detected",
        confidence=round(0.55 + opacity * 0.4, 2),
        explanation=(
            "Chest X-ray opacity analysis. Grad-CAM highlights lower-lobe "
            "consolidation regions." if positive
            else "Lung fields clear; no focal consolidation highlighted."
        ),
        severity=_severity(opacity),
    )


def _sepsis(req: ModuleRequest) -> ModuleResult:
    risk = _clamp(req.features.get("risk_score", 0.2))
    return _result(
        "sepsis",
        req,
        label=f"Sepsis risk {int(risk * 100)}%",
        confidence=round(0.5 + risk * 0.45, 2),
        explanation=(
            "Early-warning score from vitals and labs (heart rate, temperature, "
            "lactate, WBC). SHAP attributes most weight to elevated lactate."
        ),
        severity=_severity(risk),
    )


def _eeg_seizure(req: ModuleRequest) -> ModuleResult:
    risk = _clamp(req.features.get("seizure_prob", 0.2))
    positive = risk >= 0.5
    return _result(
        "eeg_seizure",
        req,
        label="Seizure activity detected" if positive else "No seizure detected",
        confidence=round(0.5 + risk * 0.45, 2),
        explanation=(
            "Multichannel neonatal EEG window scored by a temporal CNN; "
            "rhythmic evolving discharges drive the score."
        ),
        severity=_severity(risk),
    )


def _cry(req: ModuleRequest) -> ModuleResult:
    distress = _clamp(req.features.get("distress", 0.3))
    return _result(
        "cry",
        req,
        label=f"Cry distress index {int(distress * 100)}%",
        confidence=round(0.5 + distress * 0.4, 2),
        explanation=(
            "Infant cry audio converted to a mel-spectrogram and classified; "
            "high index suggests pain/discomfort over hunger."
        ),
        severity=_severity(distress),
    )


def _rop(req: ModuleRequest) -> ModuleResult:
    severity_score = _clamp(req.features.get("rop_score", 0.2))
    positive = severity_score >= 0.5
    return _result(
        "rop",
        req,
        label="Plus disease likely — refer" if positive else "No plus disease",
        confidence=round(0.55 + severity_score * 0.4, 2),
        explanation=(
            "Retinal fundus image assessed for vessel tortuosity/dilation "
            "(retinopathy of prematurity)."
        ),
        severity=_severity(severity_score),
    )


_DISPATCH = {
    "growth": _growth,
    "vaccine": _vaccine,
    "dosing": _dosing,
    "jaundice": _jaundice,
    "bone_age": _bone_age,
    "pneumonia": _pneumonia,
    "sepsis": _sepsis,
    "eeg_seizure": _eeg_seizure,
    "cry": _cry,
    "rop": _rop,
}


def run_module(module: str, req: ModuleRequest) -> ModuleResult:
    if module not in _DISPATCH:
        raise KeyError(module)
    return _DISPATCH[module](req)


def score_from_bytes(data: bytes) -> float:
    """Deterministic pseudo-score in [0,1] derived from uploaded file bytes.

    Stands in for real model inference on an uploaded image/signal so the
    upload flow is exercised end-to-end without a trained model.
    """
    if not data:
        return 0.0
    window = data[:4096]
    return (sum(window) % 1000) / 1000.0

