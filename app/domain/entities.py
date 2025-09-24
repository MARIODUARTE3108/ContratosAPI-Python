from dataclasses import dataclass, field
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import uuid4
from enum import Enum
from passlib.hash import bcrypt
from .exceptions import DomainValidationError

class PersonStatus(str, Enum):
    ativo = "ativo"
    inativo = "inativo"
    bloqueado = "bloqueado"

@dataclass(slots=True)
class Person:
    name: str
    email: str
    password_hash: str
    status: PersonStatus = PersonStatus.ativo
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @staticmethod
    def register(name: str, email: str, password: str) -> "Person":
        if len(password) < 6:
            raise DomainValidationError("senha muito curta")
        return Person(name=name, email=email, password_hash=bcrypt.hash(password))

    def verify_password(self, password: str) -> bool:
        return bcrypt.verify(password, self.password_hash)

VALID_STATUS = {"ativo","inativo","suspenso","encerrado"}

@dataclass(slots=True)
class Supplier:
    name: str
    document: str
    email: str | None = None
    phone: str | None = None
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

@dataclass(slots=True)
class Contract:
    supplier_id: str
    status: str
    value: Decimal
    category: str
    start_date: date
    end_date: date | None = None
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self):
        if self.status not in VALID_STATUS: raise DomainValidationError("status inválido")
        if self.value <= 0: raise DomainValidationError("valor deve ser > 0")
        if self.end_date and self.end_date < self.start_date: raise DomainValidationError("end_date < start_date")

    def update(self, supplier_id: str, status: str, value: Decimal, category: str, start_date: date, end_date: date | None):
        if status not in VALID_STATUS: raise DomainValidationError("status inválido")
        if value <= 0: raise DomainValidationError("valor deve ser > 0")
        if end_date and end_date < start_date: raise DomainValidationError("end_date < start_date")
        self.supplier_id, self.status, self.value, self.category, self.start_date, self.end_date = supplier_id, status, value, category, start_date, end_date
