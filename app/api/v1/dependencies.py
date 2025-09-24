from typing import AsyncIterator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.infrastructure.uow import SqlAlchemyUnitOfWork
from app.infrastructure.db import async_session_maker
from app.infrastructure.auth import decode_token

# ---- Security: HTTP Bearer (sem OAuth2/password) ----
security = HTTPBearer()

async def get_uow() -> AsyncIterator[SqlAlchemyUnitOfWork]:
    uow = SqlAlchemyUnitOfWork(async_session_maker)
    try:
        yield uow
    finally:
        await uow.dispose()

async def get_current_person_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> str:
    token = credentials.credentials  # só o token (sem o prefixo "Bearer ")
    payload = decode_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )
    return payload["sub"]
