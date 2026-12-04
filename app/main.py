from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.exceptions import (
    AppError,
    ConflictError,
    ExternalServiceError,
    ForbiddenActionError,
    NotFoundError,
)
from app.routers.health import router as health_router
from app.routers.incidents import router as incidents_router

settings = get_settings()

app = FastAPI(
    title=getattr(settings, "app_name", "Incident Triage & Runbook Backend"),
    version="0.1.0",
)

origins = getattr(settings, "cors_origin_list", ["http://localhost:5173", "http://localhost:3000"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(NotFoundError)
async def handle_not_found(_: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(ConflictError)
async def handle_conflict(_: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(ForbiddenActionError)
async def handle_forbidden(_: Request, exc: ForbiddenActionError) -> JSONResponse:
    return JSONResponse(status_code=403, content={"detail": str(exc)})


@app.exception_handler(ExternalServiceError)
async def handle_external_service(_: Request, exc: ExternalServiceError) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.exception_handler(AppError)
async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


app.include_router(health_router, prefix="/api/v1")
app.include_router(incidents_router, prefix="/api/v1")