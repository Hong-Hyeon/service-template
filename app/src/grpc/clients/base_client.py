"""
gRPC 클라이언트 기본 클래스
"""

from abc import ABC
from typing import Optional

import grpc
from grpc import aio

from src.core.config import settings
from src.core.logging import logger


class BaseGrpcClient(ABC):
    """gRPC 클라이언트 기본 클래스"""

    def __init__(
        self,
        address: str,
        timeout: float = None,
    ):
        self._address = address
        self._timeout = timeout or settings.GRPC_TIMEOUT
        self._channel: Optional[aio.Channel] = None

    async def connect(self) -> None:
        """gRPC 채널 연결"""
        logger.info(f"Connecting to gRPC server: {self._address}")

        self._channel = aio.insecure_channel(
            self._address,
            options=[
                ("grpc.keepalive_time_ms", 10000),
                ("grpc.keepalive_timeout_ms", 5000),
                ("grpc.keepalive_permit_without_calls", True),
                ("grpc.http2.max_pings_without_data", 0),
            ],
        )

        logger.info(f"Connected to gRPC server: {self._address}")

    async def close(self) -> None:
        """gRPC 채널 종료"""
        if self._channel:
            logger.info(f"Closing gRPC connection: {self._address}")
            await self._channel.close()
            self._channel = None

    @property
    def channel(self) -> aio.Channel:
        """gRPC 채널"""
        if self._channel is None:
            raise RuntimeError("gRPC channel not connected. Call connect() first.")
        return self._channel

    @property
    def timeout(self) -> float:
        """RPC 타임아웃"""
        return self._timeout

    async def health_check(self) -> bool:
        """헬스 체크"""
        try:
            # 채널 상태 확인
            state = self._channel.get_state(try_to_connect=True)
            return state in [
                grpc.ChannelConnectivity.IDLE,
                grpc.ChannelConnectivity.READY,
            ]
        except Exception:
            return False

