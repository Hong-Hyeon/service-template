"""
도메인 이벤트 기본 클래스

도메인에서 발생하는 중요한 비즈니스 이벤트를 정의합니다.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4


@dataclass
class DomainEvent(ABC):
    """
    도메인 이벤트 기본 클래스
    
    모든 도메인 이벤트는 이 클래스를 상속받습니다.
    이벤트는 불변이며, Kafka 등의 메시지 브로커로 발행될 수 있습니다.
    """

    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    version: int = 1

    @property
    @abstractmethod
    def event_type(self) -> str:
        """이벤트 타입 (Kafka 등에서 라우팅에 사용)"""
        pass

    @property
    @abstractmethod
    def topic(self) -> str:
        """Kafka 토픽 이름"""
        pass

    @property
    def partition_key(self) -> str:
        """Kafka 파티션 키 (기본값: event_id)"""
        return str(self.event_id)

    def to_dict(self) -> dict[str, Any]:
        """딕셔너리로 변환 (직렬화용)"""
        data = asdict(self)
        data["event_type"] = self.event_type
        data["topic"] = self.topic

        # UUID와 datetime을 문자열로 변환
        for key, value in data.items():
            if isinstance(value, UUID):
                data[key] = str(value)
            elif isinstance(value, datetime):
                data[key] = value.isoformat()

        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DomainEvent":
        """딕셔너리에서 생성 (역직렬화용)"""
        # 서브클래스에서 구현
        raise NotImplementedError

