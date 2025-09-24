import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import text

from app.main import app
from app.infrastructure.db import Base
from app.api.v1 import dependencies as deps

@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"

@pytest.fixture(scope="session")
async def test_session_factory():
    # shared in-memory sqlite
    engine = create_async_engine("sqlite+aiosqlite:///:memory:?cache=shared", future=True)
    # create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    return session_factory

@pytest.fixture(autouse=True, scope="session")
def override_uow_factory(test_session_factory):
    # monkeypatch the async_session_maker used by dependency to use our test DB
    deps.async_session_maker = test_session_factory
    return True

@pytest.mark.anyio
async def test_full_flow():
    async with AsyncClient(app=app, base_url="http://test") as client:
        # 1) Register person
        r = await client.post("/api/v1/persons", json={
            "name": "Tester One",
            "email": "tester@example.com",
            "password": "secret123"
        })
        assert r.status_code == 201, r.text
        person = r.json()
        assert person["email"] == "tester@example.com"

        # 2) Login
        r = await client.post("/api/v1/auth/login", json={
            "email": "tester@example.com",
            "password": "secret123"
        })
        assert r.status_code == 200, r.text
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3) Create supplier
        r = await client.post("/api/v1/suppliers", headers=headers, json={
            "name": "Fornecedor Z",
            "document": "12345678000199",
            "email": "z@corp.com",
            "phone": "11999999999"
        })
        assert r.status_code == 201, r.text
        supplier = r.json()
        supplier_id = supplier["id"]

        # 4) Create contract
        r = await client.post("/api/v1/contracts", headers=headers, json={
            "supplier_id": supplier_id,
            "status": "ativo",
            "value": 2500.50,
            "category": "Servico",
            "start_date": "2025-01-10",
            "end_date": None
        })
        assert r.status_code == 201, r.text
        contract = r.json()
        contract_id = contract["id"]

        # 5) List contracts with filters by supplier_id
        r = await client.get(f"/api/v1/contracts?supplier_id={supplier_id}", headers=headers)
        assert r.status_code == 200
        items = r.json()
        assert any(c["id"] == contract_id for c in items)

        # 6) Update contract
        r = await client.put(f"/api/v1/contracts/{contract_id}", headers=headers, json={
            "supplier_id": supplier_id,
            "status": "suspenso",
            "value": 3000.00,
            "category": "Servico",
            "start_date": "2025-01-10",
            "end_date": None
        })
        assert r.status_code == 200
        updated = r.json()
        assert updated["status"] == "suspenso"
        assert float(updated["value"]) == 3000.00

        # 7) Get by id
        r = await client.get(f"/api/v1/contracts/{contract_id}", headers=headers)
        assert r.status_code == 200
        got = r.json()
        assert got["id"] == contract_id

        # 8) Filter by supplier_name
        r = await client.get("/api/v1/contracts", headers=headers, params={"supplier_name": "Fornecedor Z"})
        assert r.status_code == 200
        items = r.json()
        assert any(c["id"] == contract_id for c in items)

        # 9) Delete contract
        r = await client.delete(f"/api/v1/contracts/{contract_id}", headers=headers)
        assert r.status_code == 204

        # 10) Ensure not found after delete
        r = await client.get(f"/api/v1/contracts/{contract_id}", headers=headers)
        assert r.status_code == 404

        # 11) List persons (auth required)
        r = await client.get("/api/v1/persons", headers=headers)
        assert r.status_code == 200
        people = r.json()
        assert any(p["email"] == "tester@example.com" for p in people)
