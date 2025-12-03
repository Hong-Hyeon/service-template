"""
도메인 엔티티 기본 클래스

모든 도메인 엔티티의 기반이 되는 추상 클래스를 정의합니다.
"""

from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4


@dataclass
class Entity(ABC):
    """
    엔티티 기본 클래스
    
    엔티티는 고유 식별자(id)를 가지며, id로 동등성을 비교합니다.
    """

    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Entity):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def _update_timestamp(self) -> None:
        """수정 시간 업데이트"""
        self.updated_at = datetime.utcnow()


@dataclass
class AggregateRoot(Entity):
    """
    Aggregate Root 기본 클래스
    
    Aggregate Root는 관련 엔티티들의 일관성 경계를 정의합니다.
    도메인 이벤트를 수집하고 발행할 수 있습니다.
    """

    _domain_events: list["DomainEvent"] = field(default_factory=list, repr=False)

    def add_domain_event(self, event: "DomainEvent") -> None:
        """도메인 이벤트 추가"""
        self._domain_events.append(event)

    def clear_domain_events(self) -> list["DomainEvent"]:
        """도메인 이벤트 반환 및 초기화"""
        events = self._domain_events.copy()
        self._domain_events.clear()
        return events

    @property
    def domain_events(self) -> list["DomainEvent"]:
        """도메인 이벤트 목록"""
        return self._domain_events.copy()


# Forward reference를 위한 import
from src.domain.events.base import DomainEvent  # noqa: E402

