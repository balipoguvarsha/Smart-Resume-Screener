"""
Main FastAPI Application Entry Point for Smart Resume Screener.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.core.config import get_settings
from backend.app.core.logging import logger
from backend.app.database.session import init_db
from backend.app.api.routes_health import router as health_router
from backend.app.api.routes_resume import router as resume_router
from backend.app.api.routes_job import router as job_router
from backend.app.api.routes_screen import router as screen_router
from backend.app.api.routes_candidates import router as candidate_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown event lifecycle."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}...")
    init_db()
    yield
    logger.info(f"Shutting down {settings.APP_NAME}...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Production-grade Smart Resume Screener combining deterministic baseline keyword "
        "matching and deep LLM semantic intelligence for multi-candidate evaluation and ranking."
    ),
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local dev flexibility
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.method} {request.url.path}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": f"An internal error occurred: {str(exc)}"},
    )


# Include API Routers under /api
app.include_router(health_router, prefix="/api")
app.include_router(resume_router, prefix="/api")
app.include_router(job_router, prefix="/api")
app.include_router(screen_router, prefix="/api")
app.include_router(candidate_router, prefix="/api")


@app.get("/", include_in_schema=False)
def root_redirect():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/health",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
