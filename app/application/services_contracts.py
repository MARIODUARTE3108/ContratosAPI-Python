from app.application.uow import UnitOfWork
from app.domain.entities import Contract
from app.domain.exceptions import NotFoundError
from app.api.v1.dtos import ContractIn, ContractFilters

class ContractService:
    def __init__(self, uow: UnitOfWork): self.uow = uow

    async def list(self, filters: ContractFilters):
        async with self.uow:
            return await self.uow.contracts.list(
                supplier_id=filters.supplier_id,
                supplier_name=filters.supplier_name,
                status=filters.status,
                min_value=filters.min_value,
                max_value=filters.max_value,
                category=filters.category,
                start_from=filters.start_from,
                end_until=filters.end_until,
                page=filters.page,
                size=filters.size,
            )

    async def get(self, contract_id: str):
        async with self.uow:
            c = await self.uow.contracts.get(contract_id)
            if not c: raise NotFoundError("Contrato não encontrado")
            return c

    async def create(self, dto: ContractIn):
        async with self.uow:
            if not await self.uow.suppliers.get(dto.supplier_id):
                raise NotFoundError("Fornecedor não encontrado para o contrato")
            c = Contract(**dto.model_dump())
            await self.uow.contracts.add(c); await self.uow.commit(); return c

    async def update(self, contract_id: str, dto: ContractIn):
        async with self.uow:
            c = await self.uow.contracts.get(contract_id)
            if not c: raise NotFoundError("Contrato não encontrado")
            if not await self.uow.suppliers.get(dto.supplier_id):
                raise NotFoundError("Fornecedor não encontrado para o contrato")
            c.update(**dto.model_dump()); await self.uow.commit(); return c

    async def delete(self, contract_id: str):
        async with self.uow:
            await self.uow.contracts.delete(contract_id); await self.uow.commit()
