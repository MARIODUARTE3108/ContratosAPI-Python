from app.application.uow import UnitOfWork
from app.domain.entities import Supplier
from app.domain.exceptions import NotFoundError
from app.api.v1.dtos import SupplierIn

class SupplierService:
    def __init__(self, uow: UnitOfWork): self.uow = uow

    async def list(self, q: str | None, page: int, size: int):
        async with self.uow:
            return await self.uow.suppliers.list(q, page, size)

    async def get(self, supplier_id: str):
        async with self.uow:
            s = await self.uow.suppliers.get(supplier_id)
            if not s: raise NotFoundError("Fornecedor não encontrado")
            return s

    async def create(self, dto: SupplierIn):
        async with self.uow:
            s = Supplier(**dto.model_dump())
            await self.uow.suppliers.add(s); await self.uow.commit(); return s

    async def update(self, supplier_id: str, dto: SupplierIn):
        async with self.uow:
            s = await self.uow.suppliers.get(supplier_id)
            if not s: raise NotFoundError("Fornecedor não encontrado")
            data = dto.model_dump()
            s.name, s.document, s.email, s.phone = data["name"], data["document"], data.get("email"), data.get("phone")
            await self.uow.commit(); return s

    async def delete(self, supplier_id: str):
        async with self.uow:
            await self.uow.suppliers.delete(supplier_id); await self.uow.commit()
