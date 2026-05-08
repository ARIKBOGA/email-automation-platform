"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from structlog import get_logger

from src.shared.config import settings
from src.shared.database import init_db, close_db
from src.shared.cache import cache
# Import models to register them with SQLAlchemy Base metadata
from src.shared import models  # noqa: F401
from src.api.v1.health import router as health_router
from src.api.v1.contacts import router as contacts_router
from src.api.v1.campaigns import router as campaigns_router
from src.api.v1.email_logs import router as email_logs_router

# Configure logging
log = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle.
    - Startup: Initialize database and cache connections
    - Shutdown: Clean up resources
    """
    # Startup
    log.info("Starting up application", app=settings.APP_NAME, version=settings.APP_VERSION)
    
    # Initialize database
    await init_db()
    log.info("Database initialized")
    
    # Connect to cache
    await cache.connect()
    log.info("Cache connected")

    yield

    # Shutdown
    log.info("Shutting down application")
    
    # Close cache
    await cache.disconnect()
    log.info("Cache disconnected")
    
    # Close database
    await close_db()
    log.info("Database closed")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Email Automation & Customer Acquisition Platform",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.is_development else ["https://example.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health_router)
app.include_router(contacts_router, prefix="/api/v1")
app.include_router(campaigns_router, prefix="/api/v1")
app.include_router(email_logs_router, prefix="/api/v1")

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint returning API information."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "docs_url": "/docs",
        "health_url": "/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD and settings.is_development,
        workers=settings.API_WORKERS if not settings.API_RELOAD else 1,
        log_level=settings.LOG_LEVEL.lower(),
    )
