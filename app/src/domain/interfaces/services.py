"""
외부 서비스 인터페이스 (Port)

다른 마이크로서비스와의 통신을 위한 인터페이스입니다.
gRPC 클라이언트 등이 이 인터페이스를 구현합니다.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from uuid import UUID


@dataclass
class UserDTO:
    """사용자 정보 DTO"""

    id: UUID
    email: str
    name: str
    is_active: bool


@dataclass
class ProductDTO:
    """상품 정보 DTO"""

    id: UUID
    name: str
    price: int
    stock: int


class ExternalServiceInterface(ABC):
    """외부 서비스 인터페이스 기본 클래스"""

    @abstractmethod
    async def health_check(self) -> bool:
        """서비스 헬스 체크"""
        pass


class UserServiceInterface(ExternalServiceInterface):
    """User Service 인터페이스"""

    @abstractmethod
    async def get_user(self, user_id: UUID) -> Optional[UserDTO]:
        """사용자 조회"""
        pass

    @abstractmethod
    async def get_users(self, user_ids: list[UUID]) -> list[UserDTO]:
        """사용자 목록 조회"""
        pass

    @abstractmethod
    async def validate_user(self, user_id: UUID) -> bool:
        """사용자 유효성 검증"""
        pass


class ProductServiceInterface(ExternalServiceInterface):
    """Product Service 인터페이스"""

    @abstractmethod
    async def get_product(self, product_id: UUID) -> Optional[ProductDTO]:
        """상품 조회"""
        pass

    @abstractmethod
    async def get_products(self, product_ids: list[UUID]) -> list[ProductDTO]:
        """상품 목록 조회"""
        pass

    @abstractmethod
    async def check_stock(self, product_id: UUID, quantity: int) -> bool:
        """재고 확인"""
        pass

