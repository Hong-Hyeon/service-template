"""
예시 Pydantic 스키마

실제 프로젝트에서는 이 파일을 참고하여 도메인별 스키마를 작성하세요.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from src.domain.entities.example import ExampleStatus


# ===================
# Request Schemas
# ===================


class ExampleCreate(BaseModel):
    """예시 엔티티 생성 요청"""

    name: str = Field(..., min_length=1, max_length=200, description="이름")
    description: Optional[str] = Field(None, max_length=1000, description="설명")
    owner_id: Optional[UUID] = Field(None, description="소유자 ID")
    metadata: Optional[dict] = Field(default_factory=dict, description="메타데이터")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Example Item",
                "description": "This is an example",
                "metadata": {"key": "value"},
            }
        }
    }


class ExampleUpdate(BaseModel):
    """예시 엔티티 수정 요청"""

    name: Optional[str] = Field(None, min_length=1, max_length=200, description="이름")
    description: Optional[str] = Field(None, max_length=1000, description="설명")
    metadata: Optional[dict] = Field(None, description="메타데이터")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Updated Name",
                "description": "Updated description",
            }
        }
    }


# ===================
# Response Schemas
# ===================


class ExampleResponse(BaseModel):
    """예시 엔티티 응답"""

    id: UUID = Field(description="ID")
    name: str = Field(description="이름")
    description: Optional[str] = Field(description="설명")
    status: ExampleStatus = Field(description="상태")
    owner_id: Optional[UUID] = Field(description="소유자 ID")
    metadata: dict = Field(description="메타데이터")
    created_at: datetime = Field(description="생성일시")
    updated_at: datetime = Field(description="수정일시")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "Example Item",
                "description": "This is an example",
                "status": "ACTIVE",
                "owner_id": "123e4567-e89b-12d3-a456-426614174001",
                "metadata": {"key": "value"},
                "created_at": "2025-01-01T00:00:00Z",
                "updated_at": "2025-01-01T00:00:00Z",
            }
        }
    }

    @classmethod
    def from_entity(cls, entity: "ExampleEntity") -> "ExampleResponse":
        """Domain Entity에서 Response 생성"""
        return cls(
            id=entity.id,
            name=entity.name,
            description=entity.description,
            status=entity.status,
            owner_id=entity.owner_id,
            metadata=entity.metadata,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )


class ExampleListResponse(BaseModel):
    """예시 엔티티 목록 응답"""

    items: list[ExampleResponse]
    total: int
    page: int
    size: int
    pages: int


# Forward reference
from src.domain.entities.example import ExampleEntity  # noqa: E402

