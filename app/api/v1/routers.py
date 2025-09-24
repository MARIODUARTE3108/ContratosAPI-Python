from fastapi import APIRouter, Depends, Query, Body, status
from typing import List
from app.api.v1.dependencies import get_uow, get_current_person_id
from app.api.v1.dtos import (
    PersonCreate, PersonOut,
    SupplierIn, SupplierOut,
    ContractIn, ContractOut, ContractFilters
)
from app.api.v1.schemas import LoginRequest, TokenResponse
from app.application.services_persons import PersonService
from app.application.services_contracts import ContractService
from app.application.services_suppliers import SupplierService
from app.infrastructure.auth import authenticate_person, create_access_token

persons_router = APIRouter(prefix="/persons", tags=["persons"])
suppliers_router = APIRouter(prefix="/suppliers", tags=["suppliers"])
contracts_router = APIRouter(prefix="/contracts", tags=["contracts"])
auth_router = APIRouter(prefix="/auth", tags=["auth"])

# ---- Persons (register + list) ----
@persons_router.post("", response_model=PersonOut, status_code=status.HTTP_201_CREATED)
async def create_person(data: PersonCreate, uow=Depends(get_uow)):
    return await PersonService(uow).create(data)

@persons_router.get("", response_model=List[PersonOut])
async def list_persons(q: str | None = None, page: int = 1, size: int = 50, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    return await PersonService(uow).list(q, page, size)

# ---- Suppliers CRUD ----
@suppliers_router.get("", response_model=List[SupplierOut])
async def list_suppliers(q: str | None = None, page: int = 1, size: int = 50, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    return await SupplierService(uow).list(q, page, size)

@suppliers_router.get("/{supplier_id}", response_model=SupplierOut)
async def get_supplier(supplier_id: str, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    return await SupplierService(uow).get(supplier_id)

@suppliers_router.post("", response_model=SupplierOut, status_code=status.HTTP_201_CREATED)
async def create_supplier(data: SupplierIn, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    return await SupplierService(uow).create(data)

@suppliers_router.put("/{supplier_id}", response_model=SupplierOut)
async def update_supplier(supplier_id: str, data: SupplierIn, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    return await SupplierService(uow).update(supplier_id, data)

@suppliers_router.delete("/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_supplier(supplier_id: str, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    await SupplierService(uow).delete(supplier_id); return None

@contracts_router.get("", response_model=List[ContractOut])
async def list_contracts(
    supplier_id: str | None = None,
    supplier_name: str | None = None,
    status_: str | None = Query(default=None, alias="status"),
    min_value: float | None = None,
    max_value: float | None = None,
    category: str | None = None,
    start_from: str | None = None,
    end_until: str | None = None,
    page: int = 1,
    size: int = 20,
    uow=Depends(get_uow),
    _=Depends(get_current_person_id),
):
    filters = ContractFilters(
        supplier_id=supplier_id,
        supplier_name=supplier_name,
        status=status_,
        min_value=min_value,
        max_value=max_value,
        category=category,
        start_from=start_from,
        end_until=end_until,
        page=page,
        size=size,
    )
    return await ContractService(uow).list(filters)

@contracts_router.get("/{contract_id}", response_model=ContractOut)
async def get_contract(contract_id: str, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    return await ContractService(uow).get(contract_id)

@contracts_router.post("", response_model=ContractOut, status_code=status.HTTP_201_CREATED)
async def create_contract(data: ContractIn, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    return await ContractService(uow).create(data)

@contracts_router.put("/{contract_id}", response_model=ContractOut)
async def update_contract(contract_id: str, data: ContractIn, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    return await ContractService(uow).update(contract_id, data)

@contracts_router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contract(contract_id: str, uow=Depends(get_uow), _=Depends(get_current_person_id)):
    await ContractService(uow).delete(contract_id); return None

@auth_router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest = Body(...), uow=Depends(get_uow)):
    p = await authenticate_person(uow, payload.email, payload.password)
    token = create_access_token({"sub": p.id})
    return TokenResponse(access_token=token)

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(persons_router)
api_router.include_router(suppliers_router)
api_router.include_router(contracts_router)
