from __future__ import annotations

from enum import Enum


class Role(str, Enum):
    """User roles, ordered by privilege for hierarchical checks."""

    NURSE = "nurse"
    DOCTOR = "doctor"
    ADMIN = "admin"


# Higher number = more privilege.
_RANK: dict[Role, int] = {
    Role.NURSE: 1,
    Role.DOCTOR: 2,
    Role.ADMIN: 3,
}


def role_satisfies(actual: Role, required: Role) -> bool:
    """True if `actual` role meets or exceeds the `required` role."""
    return _RANK[actual] >= _RANK[required]
