from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import Optional, Annotated
from decimal import Decimal
from datetime import date
from enum import Enum

# Persons
class PersonStatus(str, Enum):
    ativo = "ativo"
    inativo = "inativo"
    bloqueado = "bloqueado"

class PersonCreate(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=120)]
    email: EmailStr
    password: Annotated[str, Field(min_length=6, max_length=100)]

class PersonOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    status: PersonStatus

# Suppliers
class SupplierIn(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=120)]
    document: Annotated[str, Field(min_length=5, max_length=32)]  # CNPJ/CPF
    email: Optional[str] = None
    phone: Optional[str] = None

class SupplierOut(SupplierIn):
    id: str

# Contracts
class ContractIn(BaseModel):
    supplier_id: Annotated[str, Field(min_length=8, max_length=36)]
    status: Annotated[str, Field(pattern=r"^(ativo|inativo|suspenso|encerrado)$")]
    value: Annotated[Decimal, Field(gt=0)]
    category: Annotated[str, Field(min_length=2, max_length=80)]
    start_date: date
    end_date: Optional[date] = None

class ContractOut(ContractIn):
    id: str
    supplier_name: Optional[str] = None

class ContractFilters(BaseModel):
    supplier_id: Optional[str] = None
    supplier_name: Optional[str] = None
    status: Optional[str] = None
    min_value: Optional[Decimal] = None
    max_value: Optional[Decimal] = None
    category: Optional[str] = None
    start_from: Optional[date] = None
    end_until: Optional[date] = None
    page: int = 1
    size: int = 20
    model_config = ConfigDict(extra="ignore")
