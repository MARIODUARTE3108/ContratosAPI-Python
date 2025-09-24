from typing import Iterable, Optional
from sqlalchemy import select, delete, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
from app.domain.entities import Contract, Supplier, Person
from app.domain.repositories import ContractRepository, SupplierRepository, PersonRepository
from .models import ContractORM, SupplierORM, PersonORM

class SAPersonRepository(PersonRepository):
    def __init__(self, session: AsyncSession): self.session = session
    async def add(self, p: Person) -> None:
        self.session.add(PersonORM(id=p.id, name=p.name, email=p.email, password_hash=p.password_hash, status=p.status.value, created_at=p.created_at))
    async def get_by_email(self, email: str) -> Optional[Person]:
        res = await self.session.execute(select(PersonORM).where(PersonORM.email==email))
        o = res.scalar_one_or_none()
        if not o: return None
        return Person(id=o.id, name=o.name, email=o.email, password_hash=o.password_hash, status=o.status, created_at=o.created_at)
    async def list(self, q: str | None, page: int, size: int) -> Iterable[Person]:
        stmt = select(PersonORM)
        if q: stmt = stmt.where(PersonORM.name.ilike(f"%{q}%"))
        stmt = stmt.order_by(PersonORM.created_at.desc()).offset((page-1)*size).limit(size)
        res = await self.session.execute(stmt)
        items = res.scalars().all()
        return [Person(id=o.id, name=o.name, email=o.email, password_hash=o.password_hash, status=o.status, created_at=o.created_at) for o in items]

class SASupplierRepository(SupplierRepository):
    def __init__(self, session: AsyncSession): self.session = session
    async def add(self, s: Supplier) -> None:
        self.session.add(SupplierORM(id=s.id, name=s.name, document=s.document, email=s.email, phone=s.phone, created_at=s.created_at))
    async def get(self, supplier_id: str) -> Optional[Supplier]:
        res = await self.session.execute(select(SupplierORM).where(SupplierORM.id==supplier_id))
        o = res.scalar_one_or_none()
        if not o: return None
        return Supplier(id=o.id, name=o.name, document=o.document, email=o.email, phone=o.phone, created_at=o.created_at)
    async def list(self, q: str | None, page: int, size: int) -> Iterable[Supplier]:
        stmt = select(SupplierORM)
        if q: stmt = stmt.where(SupplierORM.name.ilike(f"%{q}%"))
        stmt = stmt.order_by(SupplierORM.created_at.desc()).offset((page-1)*size).limit(size)
        res = await self.session.execute(stmt)
        items = res.scalars().all()
        return [Supplier(id=o.id, name=o.name, document=o.document, email=o.email, phone=o.phone, created_at=o.created_at) for o in items]
    async def update(self, s: Supplier) -> None: pass
    async def delete(self, supplier_id: str) -> None:
        await self.session.execute(delete(SupplierORM).where(SupplierORM.id==supplier_id))

class SAContractRepository(ContractRepository):
    def __init__(self, session: AsyncSession): self.session = session
    async def add(self, c: Contract) -> None:
        self.session.add(ContractORM(id=c.id, supplier_id=c.supplier_id, status=c.status, value=float(c.value),
                                     category=c.category, start_date=c.start_date, end_date=c.end_date, created_at=c.created_at))
    async def get(self, contract_id: str) -> Optional[Contract]:
        res = await self.session.execute(select(ContractORM).options(selectinload(ContractORM.supplier)).where(ContractORM.id==contract_id))
        o = res.scalar_one_or_none()
        if not o: return None
        return Contract(id=o.id, supplier_id=o.supplier_id, status=o.status, value=Decimal(str(o.value)),
                        category=o.category, start_date=o.start_date, end_date=o.end_date, created_at=o.created_at)
    async def list(self, **f) -> Iterable[Contract]:
        stmt = select(ContractORM).options(selectinload(ContractORM.supplier))
        conds = []
        if f.get("supplier_id"): conds.append(ContractORM.supplier_id==f["supplier_id"])
        if f.get("supplier_name"):
            from .models import SupplierORM
            stmt = stmt.join(SupplierORM)
            conds.append(SupplierORM.name.ilike(f"%{f['supplier_name']}%"))
        if f.get("status"): conds.append(ContractORM.status==f["status"])
        if f.get("category"): conds.append(ContractORM.category.ilike(f"%{f['category']}%"))
        if f.get("min_value") is not None: conds.append(ContractORM.value>=f["min_value"])
        if f.get("max_value") is not None: conds.append(ContractORM.value<=f["max_value"])
        if f.get("start_from"): conds.append(ContractORM.start_date>=f["start_from"])
        if f.get("end_until"): conds.append(ContractORM.end_date<=f["end_until"])
        if conds: stmt = stmt.where(and_(*conds))
        page = max(int(f.get("page",1)),1); size = max(min(int(f.get("size",20)),200),1)
        stmt = stmt.order_by(ContractORM.created_at.desc()).offset((page-1)*size).limit(size)
        res = await self.session.execute(stmt); items = res.scalars().all()
        return [Contract(id=o.id, supplier_id=o.supplier_id, status=o.status, value=Decimal(str(o.value)),
                         category=o.category, start_date=o.start_date, end_date=o.end_date, created_at=o.created_at)
                for o in items]
