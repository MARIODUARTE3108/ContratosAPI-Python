from fastapi import FastAPI
from fastapi.responses import JSONResponse
from app.api.v1.routers import api_router
from app.domain.exceptions import NotFoundError, DomainValidationError
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Contratos API (DDD)", version="3.0.0")
app.include_router(api_router, prefix="/api/v1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=False,  
)

@app.get("/health")
def health(): return {"status":"ok"}

@app.exception_handler(NotFoundError)
async def nf(_, e:NotFoundError): return JSONResponse(404, {"detail": str(e)})

@app.exception_handler(DomainValidationError)
async def de(_, e:DomainValidationError): return JSONResponse(400, {"detail": str(e)})
