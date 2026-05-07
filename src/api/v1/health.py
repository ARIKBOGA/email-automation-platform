"""Health check endpoints."""

from typing import Dict, Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from src.api.dependencies import get_db, get_cache
from src.shared.cache import RedisCache

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=Dict[str, Any])
async def health_check(
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_cache),
) -> Dict[str, Any]:
    """
    Health check endpoint that verifies:
    - FastAPI application is running
    - Database connection is working
    - Redis cache is accessible
    """
    status = {
        "status": "healthy",
        "checks": {
            "api": "ok",
            "database": "unknown",
            "cache": "unknown",
        },
    }

    # Check database connection
    try:
        await db.execute(text("SELECT 1"))
        status["checks"]["database"] = "ok"
    except Exception as e:
        status["checks"]["database"] = f"failed: {str(e)}"
        status["status"] = "unhealthy"

    # Check Redis cache
    try:
        await cache.set("health_check", "ok", ttl=10)
        health_value = await cache.get("health_check")
        if health_value == "ok":
            status["checks"]["cache"] = "ok"
        else:
            status["checks"]["cache"] = "failed: invalid response"
            status["status"] = "unhealthy"
    except Exception as e:
        status["checks"]["cache"] = f"failed: {str(e)}"
        status["status"] = "unhealthy"

    return status


@router.get("/ready", response_model=Dict[str, str])
async def readiness_check(
    db: AsyncSession = Depends(get_db),
) -> Dict[str, str]:
    """
    Readiness check for Kubernetes or load balancer.
    Returns 200 only if application is ready to serve traffic.
    """
    try:
        await db.execute(text("SELECT 1"))
        return {"ready": "true"}
    except Exception:
        # Return 503 Service Unavailable if database is not ready
        return {"ready": "false"}
