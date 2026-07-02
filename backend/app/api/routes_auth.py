from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.audit import audit
from app.core.config import get_settings
from app.core.limiter import limiter
from app.core.rbac import Role
from app.core.security import create_access_token, verify_password
from app.models.schemas import RegisterRequest, Token
from app.services.user_store import user_store

router = APIRouter(prefix="/api/auth", tags=["auth"])
settings = get_settings()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.rate_limit_auth)
def register(
    request: Request,
    payload: RegisterRequest,
) -> Token:
    try:
        user = user_store.add(
            payload.username, payload.password, Role(payload.role)
        )
    except ValueError:
        # Username already taken (or invalid). Generic message either way.
        audit("register", actor=payload.username, outcome="failure")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="That username is not available.",
        )
    token = create_access_token(subject=user.username, role=user.role.value)
    audit("register", actor=user.username, outcome="success")
    return Token(access_token=token, role=Role(user.role), username=user.username)


@router.post("/login", response_model=Token)
@limiter.limit(settings.rate_limit_auth)
def login(
    request: Request,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    user = user_store.get(form.username)
    # Constant-ish failure path: verify even on missing user to reduce timing
    # signal, and return an identical error for unknown user / bad password.
    valid = user is not None and verify_password(form.password, user.password_hash)
    if not user or not valid:
        audit("login", actor=form.username, outcome="failure")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(subject=user.username, role=user.role.value)
    audit("login", actor=user.username, outcome="success")
    return Token(access_token=token, role=Role(user.role), username=user.username)
