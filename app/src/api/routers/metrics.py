"""
메트릭 라우터

성능 메트릭 및 통계를 제공합니다.
"""

from fastapi import APIRouter

from src.middleware.performance import PerformanceMiddleware


router = APIRouter(prefix="/metrics", tags=["Metrics"])


@router.get(
    "/performance",
    summary="성능 메트릭",
    description="요청 처리 성능 메트릭을 반환합니다.",
)
async def get_performance_metrics() -> dict:
    """성능 메트릭 조회"""
    return PerformanceMiddleware.get_metrics()


@router.post(
    "/reset",
    summary="메트릭 초기화",
    description="성능 메트릭을 초기화합니다.",
)
async def reset_metrics() -> dict:
    """메트릭 초기화"""
    PerformanceMiddleware.reset_metrics()
    return {"status": "ok", "message": "Metrics reset"}

