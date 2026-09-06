"""Composición y arranque de la aplicación FastAPI.

`uvicorn app.main:app` encuentra el objeto `app` de aquí.
"""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.adapters.inbound.admin_router import router as admin_router
from app.adapters.inbound.errors import register_exception_handlers
from app.adapters.inbound.public_router import router as public_router
from app.adapters.outbound.database import init_schema
from app.config import get_settings


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Al arrancar: crear las tablas que falten (idempotente). Incluye un
    # reintento de conexión, porque MariaDB puede tardar en aceptar conexiones.
    init_schema()
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(title="Avatar Catálogo API", version="0.1.0", lifespan=lifespan)
    print(">>> CORS ORIGINS EN EJECUCIÓN:", list(settings.cors_origins), flush=True)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(public_router)
    app.include_router(admin_router)

    return app


app = create_app()
