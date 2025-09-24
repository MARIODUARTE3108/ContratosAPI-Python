from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
from app.application.uow import UnitOfWork
from .repositories import SAContractRepository, SASupplierRepository, SAPersonRepository
class SqlAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self.session_factory = session_factory; self.session=None
        self.contracts=None; self.suppliers=None; self.persons=None
    async def __aenter__(self):
        self.session = self.session_factory()
        self.contracts = SAContractRepository(self.session)
        self.suppliers = SASupplierRepository(self.session)
        self.persons = SAPersonRepository(self.session)
        return self
    async def __aexit__(self, exc_type, exc, tb):
        if exc: await self.rollback()
        else: await self.commit()
        await self.session.close()
    async def commit(self): 
        if self.session: await self.session.commit()
    async def rollback(self): 
        if self.session: await self.session.rollback()
    async def dispose(self): pass
