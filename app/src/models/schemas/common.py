"""
공통 Pydantic 스키마

API 요청/응답에 사용되는 공통 스키마입니다.
"""

from datetime import datetime
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field


T = TypeVar("T")


class PaginationParams(BaseModel):
    """페이지네이션 파라미터"""

    page: int = Field(default=1, ge=1, description="페이지 번호")
    size: int = Field(default=20, ge=1, le=100, description="페이지 크기")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    @property
    def limit(self) -> int:
        return self.size


class PaginatedResponse(BaseModel, Generic[T]):
    """페이지네이션 응답"""

    items: list[T]
    total: int = Field(description="전체 아이템 수")
    page: int = Field(description="현재 페이지")
    size: int = Field(description="페이지 크기")
    pages: int = Field(description="전체 페이지 수")

    @classmethod
    def create(
        cls,
        items: list[T],
        total: int,
        page: int,
        size: int,
    ) -> "PaginatedResponse[T]":
        pages = (total + size - 1) // size  # 올림 나눗셈
        return cls(
            items=items,
            total=total,
            page=page,
            size=size,
            pages=pages,
        )


class HealthResponse(BaseModel):
    """헬스 체크 응답"""

    status: str = Field(description="상태 (ok, degraded, error)")
    version: str = Field(description="서비스 버전")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    checks: dict[str, Any] = Field(default_factory=dict, description="상세 체크 결과")


class ErrorDetail(BaseModel):
    """에러 상세 정보"""

    code: str = Field(description="에러 코드")
    message: str = Field(description="에러 메시지")
    details: Optional[dict[str, Any]] = Field(default=None, description="추가 정보")


class ErrorResponse(BaseModel):
    """에러 응답"""

    error: ErrorDetail


class SuccessResponse(BaseModel):
    """성공 응답"""

    success: bool = True
    message: str = Field(default="Operation completed successfully")
    data: Optional[dict[str, Any]] = None

