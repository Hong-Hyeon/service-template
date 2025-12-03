"""
에러 핸들링 미들웨어

모든 예외를 잡아서 일관된 형식의 에러 응답을 반환합니다.
"""

import traceback
from typing import Any

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from src.core.config import settings
from src.core.exceptions import AppException
from src.core.logging import logger


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """에러 핸들링 미들웨어"""

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        try:
            return await call_next(request)

        except AppException as e:
            # 애플리케이션 정의 예외
            return self._create_error_response(
                status_code=e.status_code,
                code=e.code,
                message=e.message,
                details=e.details,
            )

        except Exception as e:
            # 예상치 못한 예외
            logger.exception(
                "Unhandled exception",
                error=str(e),
                error_type=type(e).__name__,
            )

            # 개발 환경에서는 상세 에러 정보 포함
            details: dict[str, Any] = {}
            if settings.DEBUG:
                details = {
                    "error_type": type(e).__name__,
                    "traceback": traceback.format_exc(),
                }

            return self._create_error_response(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                code="INTERNAL_ERROR",
                message="An unexpected error occurred" if settings.is_production else str(e),
                details=details,
            )

    def _create_error_response(
        self,
        status_code: int,
        code: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> JSONResponse:
        """에러 응답 생성"""
        content = {
            "error": {
                "code": code,
                "message": message,
            }
        }

        if details:
            content["error"]["details"] = details

        return JSONResponse(
            status_code=status_code,
            content=content,
        )

