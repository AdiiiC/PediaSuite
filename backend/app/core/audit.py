from __future__ import annotations

import logging
from datetime import datetime, timezone

logger = logging.getLogger("pediasuite.audit")


def audit(action: str, *, actor: str, target: str = "-", outcome: str = "success") -> None:
    """Append a structured audit entry.

    In production this would write to an append-only sink. Here we log so the
    trail is visible and testable without external infrastructure.
    """
    logger.info(
        "audit",
        extra={
            "ts": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "actor": actor,
            "target": target,
            "outcome": outcome,
        },
    )
