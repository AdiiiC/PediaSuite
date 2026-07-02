from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone

from app.models.schemas import FindingRecord, ModuleResult


class FindingsStore:
    """In-memory, per-patient history of module findings (newest last)."""

    def __init__(self) -> None:
        self._by_patient: dict[str, list[FindingRecord]] = defaultdict(list)

    def add(self, result: ModuleResult) -> FindingRecord:
        record = FindingRecord(
            **result.model_dump(),
            recorded_at=datetime.now(timezone.utc).isoformat(),
        )
        self._by_patient[result.patient_id].append(record)
        return record

    def history(self, patient_id: str) -> list[FindingRecord]:
        return list(self._by_patient.get(patient_id, []))


findings_store = FindingsStore()
