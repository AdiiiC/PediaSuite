from __future__ import annotations

from app.models.schemas import ModuleResult, OrchestratorSummary

# Severity ordering for ranking the most urgent finding first.
_SEVERITY_RANK = {"high": 3, "moderate": 2, "low": 1}


def summarize(patient_id: str, findings: list[ModuleResult]) -> OrchestratorSummary:
    """Combine individual module results into one plain-language summary.

    This is a deterministic rules-based stand-in for the GenAI orchestrator
    agent. It ranks findings by severity and produces a clinician-friendly
    headline and recommendation.
    """
    if not findings:
        return OrchestratorSummary(
            patient_id=patient_id,
            headline="No diagnostic tools have been run yet.",
            findings=[],
            recommendation="Run one or more tools to generate a summary.",
        )

    ranked = sorted(
        findings,
        key=lambda f: (_SEVERITY_RANK[f.severity], f.confidence),
        reverse=True,
    )
    top = ranked[0]

    if top.severity == "high":
        headline = f"Attention needed: {top.label.lower()}."
        recommendation = (
            "Prioritize clinical review of the high-severity finding and "
            "consider escalation per local pediatric protocol."
        )
    elif top.severity == "moderate":
        headline = f"Notable finding: {top.label.lower()}."
        recommendation = "Correlate with clinical exam and monitor closely."
    else:
        headline = "No high-risk findings across completed tools."
        recommendation = "Routine follow-up; re-assess if symptoms change."

    return OrchestratorSummary(
        patient_id=patient_id,
        headline=headline,
        findings=ranked,
        recommendation=recommendation,
    )
