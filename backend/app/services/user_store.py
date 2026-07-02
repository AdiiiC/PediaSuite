from __future__ import annotations

from dataclasses import dataclass

from app.core.rbac import Role
from app.core.security import hash_password


@dataclass(frozen=True)
class UserRecord:
    username: str
    password_hash: str
    role: Role


# Seeded demo users (development only). Passwords are Argon2-hashed at import.
# Replace/remove before any non-local deployment.
_SEED = {
    "dr.house": ("Diagnosis!2026", Role.DOCTOR),
    "nurse.joy": ("CarePlan!2026", Role.NURSE),
    "admin": ("Admin!Secure2026", Role.ADMIN),
}


class UserStore:
    def __init__(self) -> None:
        self._users: dict[str, UserRecord] = {
            username: UserRecord(username, hash_password(pw), role)
            for username, (pw, role) in _SEED.items()
        }

    def get(self, username: str) -> UserRecord | None:
        return self._users.get(username)

    def exists(self, username: str) -> bool:
        return username in self._users

    def add(self, username: str, password: str, role: Role) -> UserRecord:
        """Create a new user. Raises ValueError if the username is taken."""
        if self.exists(username):
            raise ValueError("username already registered")
        record = UserRecord(username, hash_password(password), role)
        self._users[username] = record
        return record


user_store = UserStore()

