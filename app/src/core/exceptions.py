"""
예외 정의 모듈

애플리케이션 전체에서 사용되는 커스텀 예외를 정의합니다.
"""

from typing import Any, Optional


class AppException(Exception):
    """애플리케이션 기본 예외"""

    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: Optional[dict[str, Any]] = None,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "details": self.details,
        }


class BadRequestError(AppException):
    """잘못된 요청 (400)"""

    def __init__(
        self,
        message: str = "Bad request",
        code: str = "BAD_REQUEST",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message, code, 400, details)


class UnauthorizedError(AppException):
    """인증 실패 (401)"""

    def __init__(
        self,
        message: str = "Unauthorized",
        code: str = "UNAUTHORIZED",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message, code, 401, details)


class ForbiddenError(AppException):
    """권한 없음 (403)"""

    def __init__(
        self,
        message: str = "Forbidden",
        code: str = "FORBIDDEN",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message, code, 403, details)


class NotFoundError(AppException):
    """리소스 없음 (404)"""

    def __init__(
        self,
        message: str = "Resource not found",
        code: str = "NOT_FOUND",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message, code, 404, details)


class ConflictError(AppException):
    """충돌 (409)"""

    def __init__(
        self,
        message: str = "Resource conflict",
        code: str = "CONFLICT",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message, code, 409, details)


class ValidationError(AppException):
    """유효성 검사 실패 (422)"""

    def __init__(
        self,
        message: str = "Validation error",
        code: str = "VALIDATION_ERROR",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message, code, 422, details)


class InternalServerError(AppException):
    """서버 오류 (500)"""

    def __init__(
        self,
        message: str = "Internal server error",
        code: str = "INTERNAL_ERROR",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message, code, 500, details)


class ServiceUnavailableError(AppException):
    """서비스 불가 (503)"""

    def __init__(
        self,
        message: str = "Service unavailable",
        code: str = "SERVICE_UNAVAILABLE",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message, code, 503, details)


# ===================
# Domain Specific Exceptions
# ===================


class DomainException(AppException):
    """도메인 예외 기본 클래스"""

    pass


class EntityNotFoundError(DomainException):
    """엔티티를 찾을 수 없음"""

    def __init__(
        self,
        entity_type: str,
        entity_id: str,
    ):
        super().__init__(
            message=f"{entity_type} with id '{entity_id}' not found",
            code=f"{entity_type.upper()}_NOT_FOUND",
            status_code=404,
            details={"entity_type": entity_type, "entity_id": entity_id},
        )
        self.entity_type = entity_type
        self.entity_id = entity_id


class BusinessRuleViolationError(DomainException):
    """비즈니스 규칙 위반"""

    def __init__(
        self,
        message: str,
        rule: str,
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="BUSINESS_RULE_VIOLATION",
            status_code=422,
            details={"rule": rule, **(details or {})},
        )
        self.rule = rule

