"""
예시 도메인 이벤트

실제 프로젝트에서는 이 파일을 참고하여 도메인 이벤트를 작성하세요.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional
from uuid import UUID, uuid4

from .base import DomainEvent


@dataclass
class ExampleCreatedEvent(DomainEvent):
    """예시 엔티티 생성 이벤트"""

    entity_id: UUID = field(default_factory=uuid4)
    name: str = ""
    owner_id: Optional[UUID] = None

    @property
    def event_type(self) -> str:
        return "example.created"

    @property
    def topic(self) -> str:
        return "example.entity.created"

    @property
    def partition_key(self) -> str:
        """엔티티 ID를 파티션 키로 사용 (같은 엔티티의 이벤트는 순서 보장)"""
        return str(self.entity_id)


@dataclass
class ExampleUpdatedEvent(DomainEvent):
    """예시 엔티티 수정 이벤트"""

    entity_id: UUID = field(default_factory=uuid4)
    field: str = ""
    old_value: Any = None
    new_value: Any = None

    @property
    def event_type(self) -> str:
        return "example.updated"

    @property
    def topic(self) -> str:
        return "example.entity.updated"

    @property
    def partition_key(self) -> str:
        return str(self.entity_id)


@dataclass
class ExampleDeletedEvent(DomainEvent):
    """예시 엔티티 삭제 이벤트"""

    entity_id: UUID = field(default_factory=uuid4)
    deleted_by: Optional[UUID] = None

    @property
    def event_type(self) -> str:
        return "example.deleted"

    @property
    def topic(self) -> str:
        return "example.entity.deleted"

    @property
    def partition_key(self) -> str:
        return str(self.entity_id)

