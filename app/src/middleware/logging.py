"""
로깅 미들웨어

모든 HTTP 요청/응답을 로깅합니다.
"""

import time
from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from structlog.contextvars import bind_contextvars, clear_contextvars

from src.core.logging import logger


class LoggingMiddleware(BaseHTTPMiddleware):
    """요청/응답 로깅 미들웨어"""

    # 로깅 제외 경로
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
        # 제외 경로 확인
        if request.url.path in self.EXCLUDED_PATHS:
            return await call_next(request)

        # 요청 ID 생성 또는 추출
        request_id = request.headers.get("X-Request-ID", str(uuid4()))

        # 컨텍스트 변수 바인딩
        clear_contextvars()
        bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            client_ip=self._get_client_ip(request),
        )

        # 요청 시작 로깅
        start_time = time.perf_counter()
        logger.info(
            "Request started",
            query_params=dict(request.query_params),
        )

        try:
            # 요청 처리
            response = await call_next(request)

            # 응답 시간 계산
            elapsed_ms = (time.perf_counter() - start_time) * 1000

            # 응답 로깅
            logger.info(
                "Request completed",
                status_code=response.status_code,
                elapsed_ms=round(elapsed_ms, 2),
            )

            # 응답 헤더에 요청 ID 추가
            response.headers["X-Request-ID"] = request_id

            return response

        except Exception as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            logger.error(
                "Request failed",
                error=str(e),
                error_type=type(e).__name__,
                elapsed_ms=round(elapsed_ms, 2),
            )
            raise

        finally:
            clear_contextvars()

    def _get_client_ip(self, request: Request) -> str:
        """클라이언트 IP 추출"""
        # X-Forwarded-For 헤더 확인 (프록시 뒤에 있는 경우)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        # X-Real-IP 헤더 확인
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        # 직접 연결된 클라이언트 IP
        if request.client:
            return request.client.host

        return "unknown"

