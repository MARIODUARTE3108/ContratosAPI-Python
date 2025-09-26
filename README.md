# Contratos MODEC — FastAPI + DDD (camadas) + SQLite + JWT

Sistema de **gestão de contratos** com módulos de **cadastro de pessoas**, **empresas** e **autenticação via JWT**. Arquitetura em **camadas (DDD/Clean)**, persistência com **SQLAlchemy + SQLite**, **criação automática do schema** no startup e **OpenAPI/Swagger** embutido pelo FastAPI.

---

## Visão geral
Este backend permite:
- Autenticar usuários e emitir **tokens JWT**;
- Cadastrar **Pessoas** (usuários internos/externos);
- Cadastrar **Empresas**;
- Criar/atualizar **Contratos** vinculados a Empresas e Pessoas;
- Consultar e filtrar dados.

O **SQLite** simplifica a execução local (arquivo). Em produção, recomenda-se **PostgreSQL**, **MySQL** ou **SQL Server**.

---

## Arquitetura (pastas)

```
/app
  /api                         # Apresentação (routers FastAPI)
    /v1
      auth.py
      people.py
      companies.py
      contracts.py
    deps.py
  /application                 # Casos de uso (services), DTOs/validators
  /domain                      # Entidades, Agregados, Regras, Interfaces de repositório
  /infrastructure              # DB (SQLAlchemy), Repositórios (impl), Auth/JWT, Seeds
    db.py
    models.py
    repositories/
    auth/
  /core                        # Config, segurança, logging
    config.py
    security.py
  main.py                      # Cria a app, registra routers e cria o schema
/tests
  /integration
  /unit
```

**Fluxo alto nível**:
```
[FastAPI Routers] → Services (Application) → Repositórios (Infrastructure) → Session/Engine (SQLAlchemy) → SQLite
                                           ↳ Schemas/DTOs (Pydantic)
```

---

## Tecnologias
- **Python 3.11+**
- **FastAPI** (+ Swagger/Redoc)
- **SQLAlchemy 2 (async)** + **SQLite (aiosqlite)**
- **JWT** (python-jose/PyJWT) + **bcrypt** (passlib)
- **Pydantic v2** (validação)
- **CORS** (middleware FastAPI)
- **Alembic** (opcional, migrações)

---

## Pré-requisitos
- **Python 3.11+**
- **Git**
- Nenhuma instalação de DB necessária (SQLite arquivo local)

---

## Instalação

### 1) Clonar
```bash
git clone https://github.com/<sua-org>/ContratosAPI-Python.git
cd ContratosAPI-Python
```

### 2) Ambiente virtual e dependências
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Como rodar

### Desenvolvimento (hot-reload)
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```
- **Swagger UI**: http://localhost:8080/docs  
- **ReDoc**: http://localhost:8080/redoc

### Produção (exemplos)
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080 --workers 4
# ou
gunicorn -k uvicorn.workers.UvicornWorker app.main:app -b 0.0.0.0:8080 -w 4
```

---

## Criação automática do banco (SQLite)
No evento de **startup** (em `app/main.py`) é executado:
```python
async with engine.begin() as conn:
    await conn.run_sync(Base.metadata.create_all)
```
Isto **cria** as tabelas na primeira execução, sem precisar de migrações.  
> Em ambientes com versionamento de schema, utilize **Alembic**.
