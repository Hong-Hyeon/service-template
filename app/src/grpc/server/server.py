"""
gRPC 서버

다른 마이크로서비스에서 호출할 수 있는 gRPC 서비스를 제공합니다.
"""

import asyncio
from typing import Optional

import grpc
from grpc import aio
from grpc_reflection.v1alpha import reflection

from src.core.config import settings
from src.core.logging import logger

# gRPC 서버 인스턴스
_server: Optional[aio.Server] = None


async def start_grpc_server() -> aio.Server:
    """
    gRPC 서버 시작
    
    Returns:
        gRPC 서버 인스턴스
    """
    global _server

    logger.info(
        "Starting gRPC server...",
        port=settings.GRPC_PORT,
    )

    _server = aio.server(
        options=[
            ("grpc.max_send_message_length", 50 * 1024 * 1024),
            ("grpc.max_receive_message_length", 50 * 1024 * 1024),
            ("grpc.keepalive_time_ms", 10000),
            ("grpc.keepalive_timeout_ms", 5000),
        ],
    )

    # TODO: 서비스 등록
    # from generated.example import example_pb2, example_pb2_grpc
    # from src.grpc.server.servicers import ExampleServicer
    # example_pb2_grpc.add_ExampleServiceServicer_to_server(
    #     ExampleServicer(), _server
    # )

    # Reflection 활성화 (개발 환경에서만)
    if settings.is_development:
        SERVICE_NAMES = (
            # example_pb2.DESCRIPTOR.services_by_name["ExampleService"].full_name,
            reflection.SERVICE_NAME,
        )
        reflection.enable_server_reflection(SERVICE_NAMES, _server)

    # 서버 시작
    listen_addr = f"[::]:{settings.GRPC_PORT}"
    _server.add_insecure_port(listen_addr)

    await _server.start()
    logger.info("gRPC server started", address=listen_addr)

    return _server


async def stop_grpc_server() -> None:
    """gRPC 서버 종료"""
    global _server

    if _server:
        logger.info("Stopping gRPC server...")
        await _server.stop(grace=5)
        _server = None
        logger.info("gRPC server stopped")


async def serve_grpc() -> None:
    """gRPC 서버 실행 (독립 실행 시)"""
    server = await start_grpc_server()
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve_grpc())

