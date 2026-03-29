from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router
from app.core.config import settings
from app.core.container import services

app = FastAPI(title=settings.app_name, version="1.0.0")
app.include_router(router, prefix="/api")


@app.get("/")
def root() -> dict:
    return {
        "name": settings.app_name,
        "docs": "/docs",
        "endpoints": ["/api/health", "/api/ingest", "/api/overview", "/api/assistant", "/api/explain"],
    }
