from __future__ import annotations

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.core.rbac import Role, role_satisfies
from app.core.security import decode_access_token
from app.models.schemas import CurrentUser

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

_CREDENTIALS_EXC = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> CurrentUser:
    payload = decode_access_token(token)
    if payload is None:
        raise _CREDENTIALS_EXC
    username = payload.get("sub")
    role_value = payload.get("role")
    if not username or role_value not in {r.value for r in Role}:
        raise _CREDENTIALS_EXC
    return CurrentUser(username=username, role=Role(role_value))


def require_role(required: Role):
    """Dependency factory enforcing a minimum role."""

    def _guard(
        user: Annotated[CurrentUser, Depends(get_current_user)],
    ) -> CurrentUser:
        if not role_satisfies(user.role, required):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient privileges for this action",
            )
        return user

    return _guard


CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]
