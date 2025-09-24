from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from passlib.hash import bcrypt
from app.config import settings
from app.application.uow import UnitOfWork
from app.domain.entities import PersonStatus
def create_access_token(data: dict) -> str:
    to_encode = data.copy(); exp = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    to_encode.update({"exp": exp}); return jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algo)
def decode_token(token: str):
    try: return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algo])
    except JWTError: return None
class PersonDTO: 
    def __init__(self, id: str): self.id=id
async def authenticate_person(uow: UnitOfWork, email: str, password: str) -> PersonDTO:
    async with uow:
        p = await uow.persons.get_by_email(email)
        if not p or not bcrypt.verify(password, p.password_hash):
            from fastapi import HTTPException, status; raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas")
        return PersonDTO(id=p.id)
