"""
GraphQL 타입 정의
"""

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID

import strawberry


@strawberry.enum
class ExampleStatusType(Enum):
    """예시 상태"""

    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    DELETED = "DELETED"


@strawberry.type
class ExampleType:
    """예시 엔티티 타입"""

    id: UUID
    name: str
    description: Optional[str]
    status: ExampleStatusType
    owner_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_entity(cls, entity: "ExampleEntity") -> "ExampleType":
        """Domain Entity에서 GraphQL 타입 생성"""
        return cls(
            id=entity.id,
            name=entity.name,
            description=entity.description,
            status=ExampleStatusType(entity.status.value),
            owner_id=entity.owner_id,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )


@strawberry.type
class ExampleConnection:
    """예시 엔티티 연결 (페이지네이션)"""

    items: list[ExampleType]
    total_count: int
    has_next_page: bool


@strawberry.input
class CreateExampleInput:
    """예시 엔티티 생성 입력"""

    name: str
    description: Optional[str] = None
    owner_id: Optional[UUID] = None


@strawberry.input
class UpdateExampleInput:
    """예시 엔티티 수정 입력"""

    name: Optional[str] = None
    description: Optional[str] = None


@strawberry.type
class ExamplePayload:
    """예시 엔티티 응답 페이로드"""

    example: Optional[ExampleType] = None
    errors: list[str] = strawberry.field(default_factory=list)

    @property
    def success(self) -> bool:
        return len(self.errors) == 0


# Forward reference
from src.domain.entities.example import ExampleEntity  # noqa: E402, F401

