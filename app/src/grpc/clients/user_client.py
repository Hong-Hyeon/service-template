"""
User Service gRPC 클라이언트

예시 클라이언트입니다. 실제 프로젝트에서는 Proto 파일을 기반으로 구현하세요.
"""

from typing import Optional
from uuid import UUID

import grpc

from src.core.config import settings
from src.core.logging import logger
from src.domain.interfaces.services import UserServiceInterface, UserDTO
from .base_client import BaseGrpcClient


class UserServiceClient(BaseGrpcClient, UserServiceInterface):
    """
    User Service gRPC 클라이언트
    
    UserServiceInterface를 구현하여 Domain Layer에서 사용할 수 있습니다.
    """

    def __init__(self):
        super().__init__(
            address=settings.USER_SERVICE_GRPC_URL,
        )
        self._stub = None

    async def connect(self) -> None:
        """연결 및 Stub 초기화"""
        await super().connect()

        # TODO: 실제 Proto에서 생성된 Stub 사용
        # from generated.user import user_pb2_grpc
        # self._stub = user_pb2_grpc.UserServiceStub(self.channel)

    async def get_user(self, user_id: UUID) -> Optional[UserDTO]:
        """사용자 조회"""
        try:
            # TODO: 실제 gRPC 호출
            # request = user_pb2.GetUserRequest(user_id=str(user_id))
            # response = await self._stub.GetUser(request, timeout=self.timeout)
            #
            # if not response.user.id:
            #     return None
            #
            # return UserDTO(
            #     id=UUID(response.user.id),
            #     email=response.user.email,
            #     name=response.user.name,
            #     is_active=response.user.is_active,
            # )

            # 임시 구현
            logger.warning("UserServiceClient.get_user is not implemented")
            return None

        except grpc.aio.AioRpcError as e:
            if e.code() == grpc.StatusCode.NOT_FOUND:
                return None
            logger.error(f"gRPC error: {e.code()} - {e.details()}")
            raise

    async def get_users(self, user_ids: list[UUID]) -> list[UserDTO]:
        """사용자 목록 조회"""
        # TODO: 실제 gRPC 호출
        logger.warning("UserServiceClient.get_users is not implemented")
        return []

    async def validate_user(self, user_id: UUID) -> bool:
        """사용자 유효성 검증"""
        user = await self.get_user(user_id)
        return user is not None and user.is_active

