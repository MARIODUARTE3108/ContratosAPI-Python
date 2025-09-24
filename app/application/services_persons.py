from app.application.uow import UnitOfWork
from app.domain.entities import Person
from app.api.v1.dtos import PersonCreate
from app.domain.exceptions import DomainValidationError

class PersonService:
    def __init__(self, uow: UnitOfWork): self.uow = uow

    async def create(self, dto: PersonCreate):
        async with self.uow:
            existing = await self.uow.persons.get_by_email(dto.email)
            if existing:
                raise DomainValidationError("email já cadastrado")
            p = Person.register(dto.name, dto.email, dto.password)
            await self.uow.persons.add(p); await self.uow.commit(); return p

    async def list(self, q: str | None, page: int, size: int):
        async with self.uow:
            return await self.uow.persons.list(q, page, size)
