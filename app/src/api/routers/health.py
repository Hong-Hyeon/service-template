"""
헬스 체크 라우터

Kubernetes liveness/readiness probe 및 상세 헬스 체크를 제공합니다.
"""

from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.database import get_db
from src.core.config import settings
from src.infrastructure.cache.redis_client import get_redis_client
from src.models.schemas.common import HealthResponse


router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    response_model=HealthResponse,
    summary="상세 헬스 체크",
    description="데이터베이스, Redis 등 모든 의존성의 상태를 확인합니다.",
)
async def health_check(
    db: AsyncSession = Depends(get_db),
) -> HealthResponse:
    """상세 헬스 체크"""
    checks = {}
    overall_status = "ok"

    # Database 체크
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = {"status": "ok"}
    except Exception as e:
        checks["database"] = {"status": "error", "error": str(e)}
        overall_status = "degraded"

    # Redis 체크
    try:
        redis = get_redis_client()
        if await redis.ping():
            checks["redis"] = {"status": "ok"}
        else:
            checks["redis"] = {"status": "error", "error": "Ping failed"}
            overall_status = "degraded"
    except RuntimeError:
        checks["redis"] = {"status": "not_configured"}
    except Exception as e:
        checks["redis"] = {"status": "error", "error": str(e)}
        overall_status = "degraded"

    return HealthResponse(
        status=overall_status,
        version=settings.APP_VERSION,
        timestamp=datetime.utcnow(),
        checks=checks,
    )


@router.get(
    "/live",
    summary="Liveness Probe",
    description="서비스가 실행 중인지 확인합니다.",
)
async def liveness() -> dict:
    """Kubernetes liveness probe"""
    return {"status": "ok"}


@router.get(
    "/ready",
    summary="Readiness Probe",
    description="서비스가 트래픽을 받을 준비가 되었는지 확인합니다.",
)
async def readiness(
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Kubernetes readiness probe"""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "error": str(e)}

