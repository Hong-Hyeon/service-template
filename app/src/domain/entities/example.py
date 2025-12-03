"""
예시 도메인 엔티티

실제 프로젝트에서는 이 파일을 참고하여 도메인 엔티티를 작성하세요.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from .base import AggregateRoot
from src.domain.events.example import ExampleCreatedEvent, ExampleUpdatedEvent


class ExampleStatus(str, Enum):
    """예시 상태"""

    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    DELETED = "DELETED"


@dataclass
class ExampleEntity(AggregateRoot):
    """
    예시 엔티티 (Aggregate Root)
    
    실제 프로젝트에서는 Order, User, Product 등의 도메인 엔티티를 작성합니다.
    """

    name: str = ""
    description: Optional[str] = None
    status: ExampleStatus = ExampleStatus.DRAFT
    owner_id: Optional[UUID] = None
    metadata: dict = field(default_factory=dict)

    # ===================
    # Factory Methods
    # ===================

    @classmethod
    def create(
        cls,
        name: str,
        description: Optional[str] = None,
        owner_id: Optional[UUID] = None,
        metadata: Optional[dict] = None,
    ) -> "ExampleEntity":
        """새 엔티티 생성"""
        entity = cls(
            id=uuid4(),
            name=name,
            description=description,
            status=ExampleStatus.DRAFT,
            owner_id=owner_id,
            metadata=metadata or {},
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        # 도메인 이벤트 추가
        entity.add_domain_event(
            ExampleCreatedEvent(
                entity_id=entity.id,
                name=entity.name,
                owner_id=entity.owner_id,
            )
        )

        return entity

    # ===================
    # Business Logic
    # ===================

    def activate(self) -> None:
        """엔티티 활성화"""
        if self.status == ExampleStatus.DELETED:
            raise ValueError("Cannot activate deleted entity")

        self.status = ExampleStatus.ACTIVE
        self._update_timestamp()

        self.add_domain_event(
            ExampleUpdatedEvent(
                entity_id=self.id,
                field="status",
                old_value=self.status.value,
                new_value=ExampleStatus.ACTIVE.value,
            )
        )

    def deactivate(self) -> None:
        """엔티티 비활성화"""
        if self.status == ExampleStatus.DELETED:
            raise ValueError("Cannot deactivate deleted entity")

        self.status = ExampleStatus.INACTIVE
        self._update_timestamp()

    def delete(self) -> None:
        """엔티티 삭제 (소프트 삭제)"""
        self.status = ExampleStatus.DELETED
        self._update_timestamp()

    def update_name(self, name: str) -> None:
        """이름 업데이트"""
        if not name or not name.strip():
            raise ValueError("Name cannot be empty")

        old_name = self.name
        self.name = name.strip()
        self._update_timestamp()

        self.add_domain_event(
            ExampleUpdatedEvent(
                entity_id=self.id,
                field="name",
                old_value=old_name,
                new_value=self.name,
            )
        )

    def update_description(self, description: Optional[str]) -> None:
        """설명 업데이트"""
        self.description = description
        self._update_timestamp()

    def update_metadata(self, key: str, value: any) -> None:
        """메타데이터 업데이트"""
        self.metadata[key] = value
        self._update_timestamp()

    # ===================
    # Query Methods
    # ===================

    @property
    def is_active(self) -> bool:
        """활성 상태 여부"""
        return self.status == ExampleStatus.ACTIVE

    @property
    def is_deleted(self) -> bool:
        """삭제 상태 여부"""
        return self.status == ExampleStatus.DELETED

    def can_be_modified(self) -> bool:
        """수정 가능 여부"""
        return self.status != ExampleStatus.DELETED

