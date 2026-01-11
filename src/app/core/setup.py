from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.config import settings
from app.core.db import close_db
from app.api.v1 import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await close_db()

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        lifespan=lifespan,
    )   
    
    app.include_router(router, prefix="/api/v1")

    @app.get("/health")
    async def health():
        """Basic health check"""
        return {"status": "healthy", "service": "api"}

    @app.get("/health/worker")
    async def worker_health():
        """Check ARQ worker health (external service)"""
        try:
            import httpx
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get("http://worker:8002/health")
                if response.status_code == 200:
                    return {"status": "healthy", "service": "worker"}
                else:
                    return {"status": "unhealthy", "service": "worker"}
        except Exception:
            return {"status": "unhealthy", "service": "worker"}

    @app.get("/health/full")
    async def full_health():
        """Full health check including external worker"""
        try:
            import httpx
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get("http://worker:8002/health")
                worker_status = "healthy" if response.status_code == 200 else "unhealthy"
        except Exception:
            worker_status = "unreachable"

        return {
            "status": "healthy" if worker_status == "healthy" else "degraded",
            "services": {
                "api": "healthy",
                "worker": worker_status,
            }
        }

    return app
