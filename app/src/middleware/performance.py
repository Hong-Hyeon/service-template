"""
성능 모니터링 미들웨어

요청 처리 시간, 메모리 사용량 등을 모니터링합니다.
"""

import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response


@dataclass
class EndpointMetrics:
    """엔드포인트별 메트릭"""

    total_requests: int = 0
    total_errors: int = 0
    total_duration_ms: float = 0.0
    min_duration_ms: float = float("inf")
    max_duration_ms: float = 0.0
    status_codes: dict[int, int] = field(default_factory=lambda: defaultdict(int))
    last_request_at: datetime | None = None

    @property
    def avg_duration_ms(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return self.total_duration_ms / self.total_requests

    @property
    def error_rate(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return self.total_errors / self.total_requests * 100

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_requests": self.total_requests,
            "total_errors": self.total_errors,
            "error_rate_percent": round(self.error_rate, 2),
            "avg_duration_ms": round(self.avg_duration_ms, 2),
            "min_duration_ms": round(self.min_duration_ms, 2) if self.min_duration_ms != float("inf") else 0,
            "max_duration_ms": round(self.max_duration_ms, 2),
            "status_codes": dict(self.status_codes),
            "last_request_at": self.last_request_at.isoformat() if self.last_request_at else None,
        }


class PerformanceMiddleware(BaseHTTPMiddleware):
    """성능 모니터링 미들웨어"""

    # 메트릭 저장소 (싱글톤)
    _metrics: dict[str, EndpointMetrics] = defaultdict(EndpointMetrics)
    _start_time: datetime = datetime.utcnow()

    # 모니터링 제외 경로
    EXCLUDED_PATHS = {
        "/health",
        "/health/live",
        "/health/ready",
        "/metrics",
        "/docs",
        "/redoc",
        "/openapi.json",
    }

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        path = request.url.path

        # 제외 경로 확인
        if path in self.EXCLUDED_PATHS:
            return await call_next(request)

        # 메트릭 키 생성 (메서드 + 경로)
        metric_key = f"{request.method} {path}"

        # 요청 처리 시간 측정
        start_time = time.perf_counter()

        try:
            response = await call_next(request)
            duration_ms = (time.perf_counter() - start_time) * 1000

            # 메트릭 업데이트
            self._update_metrics(metric_key, duration_ms, response.status_code)

            # 응답 헤더에 처리 시간 추가
            response.headers["X-Response-Time"] = f"{duration_ms:.2f}ms"

            return response

        except Exception:
            duration_ms = (time.perf_counter() - start_time) * 1000
            self._update_metrics(metric_key, duration_ms, 500, is_error=True)
            raise

    def _update_metrics(
        self,
        metric_key: str,
        duration_ms: float,
        status_code: int,
        is_error: bool = False,
    ) -> None:
        """메트릭 업데이트"""
        metrics = self._metrics[metric_key]

        metrics.total_requests += 1
        metrics.total_duration_ms += duration_ms
        metrics.min_duration_ms = min(metrics.min_duration_ms, duration_ms)
        metrics.max_duration_ms = max(metrics.max_duration_ms, duration_ms)
        metrics.status_codes[status_code] += 1
        metrics.last_request_at = datetime.utcnow()

        if is_error or status_code >= 500:
            metrics.total_errors += 1

    @classmethod
    def get_metrics(cls) -> dict[str, Any]:
        """전체 메트릭 반환"""
        total_requests = sum(m.total_requests for m in cls._metrics.values())
        total_errors = sum(m.total_errors for m in cls._metrics.values())

        return {
            "uptime_seconds": (datetime.utcnow() - cls._start_time).total_seconds(),
            "total_requests": total_requests,
            "total_errors": total_errors,
            "error_rate_percent": round(total_errors / total_requests * 100, 2) if total_requests > 0 else 0,
            "endpoints": {key: metrics.to_dict() for key, metrics in cls._metrics.items()},
        }

    @classmethod
    def reset_metrics(cls) -> None:
        """메트릭 초기화"""
        cls._metrics.clear()
        cls._start_time = datetime.utcnow()

