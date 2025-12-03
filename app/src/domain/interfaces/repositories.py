"""
Repository 인터페이스 (Port)

Domain Layer에서 정의하는 추상 인터페이스입니다.
Infrastructure Layer에서 구체적인 구현을 제공합니다.
"""

from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar
from uuid import UUID

from src.domain.entities.base import Entity

# 제네릭 타입 변수
T = TypeVar("T", bound=Entity)


class Repository(ABC, Generic[T]):
    """
    Repository 기본 인터페이스
    
    모든 Repository는 이 인터페이스를 상속받습니다.
    """

    @abstractmethod
    async def get_by_id(self, id: UUID) -> Optional[T]:
        """ID로 엔티티 조회"""
        pass

    @abstractmethod
    async def save(self, entity: T) -> T:
        """엔티티 저장 (생성 또는 수정)"""
        pass

    @abstractmethod
    async def delete(self, id: UUID) -> bool:
        """엔티티 삭제"""
        pass

    @abstractmethod
    async def exists(self, id: UUID) -> bool:
        """엔티티 존재 여부 확인"""
        pass


class ExampleRepository(Repository["ExampleEntity"]):
    """
    예시 엔티티 Repository 인터페이스
    
    실제 프로젝트에서는 이 인터페이스를 참고하여 도메인별 Repository를 정의합니다.
    """

    @abstractmethod
    async def get_by_id(self, id: UUID) -> Optional["ExampleEntity"]:
        pass

    @abstractmethod
    async def save(self, entity: "ExampleEntity") -> "ExampleEntity":
        pass

    @abstractmethod
    async def delete(self, id: UUID) -> bool:
        pass

    @abstractmethod
    async def exists(self, id: UUID) -> bool:
        pass

    # 도메인 특화 메서드
    @abstractmethod
    async def find_by_owner_id(
        self,
        owner_id: UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> list["ExampleEntity"]:
        """소유자 ID로 엔티티 목록 조회"""
        pass

    @abstractmethod
    async def find_by_status(
        self,
        status: "ExampleStatus",
        limit: int = 20,
        offset: int = 0,
    ) -> list["ExampleEntity"]:
        """상태로 엔티티 목록 조회"""
        pass

    @abstractmethod
    async def count_by_owner_id(self, owner_id: UUID) -> int:
        """소유자 ID로 엔티티 수 조회"""
        pass


# Forward references
from src.domain.entities.example import ExampleEntity, ExampleStatus  # noqa: E402

