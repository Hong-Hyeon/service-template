"""
FastAPI 애플리케이션 메인 모듈
"""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.core.logging import setup_logging, logger
from src.middleware import (
    ErrorHandlingMiddleware,
    LoggingMiddleware,
    PerformanceMiddleware,
)
from src.api.routers import health_router, metrics_router, example_router
from src.api.graphql.schema import get_graphql_router
from src.infrastructure.database import init_db, close_db
from src.infrastructure.cache import init_redis, close_redis
from src.infrastructure.messaging import init_kafka_producer, close_kafka_producer
from src.grpc.server import start_grpc_server, stop_grpc_server


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    애플리케이션 생명주기 관리
    
    시작 시:
    - 로깅 초기화
    - 데이터베이스 연결
    - Redis 연결
    - Kafka Producer 초기화
    - gRPC 서버 시작
    
    종료 시:
    - gRPC 서버 종료
    - Kafka Producer 종료
    - Redis 연결 종료
    - 데이터베이스 연결 종료
    """
    # ==================
    # Startup
    # ==================
    setup_logging()
    logger.info(
        "Starting application...",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
    )

    # Database
    await init_db()

    # Redis (선택적)
    try:
        await init_redis()
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}")

    # Kafka Producer (선택적)
    try:
        await init_kafka_producer()
    except Exception as e:
        logger.warning(f"Kafka connection failed: {e}")

    # gRPC Server (백그라운드)
    grpc_task = asyncio.create_task(start_grpc_server())

    logger.info("Application started")

    yield

    # ==================
    # Shutdown
    # ==================
    logger.info("Shutting down application...")

    # gRPC Server
    await stop_grpc_server()
    grpc_task.cancel()

    # Kafka Producer
    await close_kafka_producer()

    # Redis
    await close_redis()

    # Database
    await close_db()

    logger.info("Application stopped")


def create_app() -> FastAPI:
    """FastAPI 애플리케이션 생성"""

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Service Template - FastAPI + gRPC + GraphQL",
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
        openapi_url="/openapi.json" if settings.is_development else None,
        lifespan=lifespan,
    )

    # ==================
    # Middleware (역순으로 실행됨)
    # ==================
    # 3. Performance (가장 먼저 실행)
    app.add_middleware(PerformanceMiddleware)

    # 2. Logging
    app.add_middleware(LoggingMiddleware)

    # 1. Error Handling (가장 나중에 실행)
    app.add_middleware(ErrorHandlingMiddleware)

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ==================
    # Routers
    # ==================
    # Health & Metrics
    app.include_router(health_router, prefix=settings.API_V1_PREFIX)
    app.include_router(metrics_router, prefix=settings.API_V1_PREFIX)

    # Domain APIs
    app.include_router(example_router, prefix=settings.API_V1_PREFIX)

    # GraphQL
    graphql_router = get_graphql_router()
    app.include_router(graphql_router)

    return app


# 애플리케이션 인스턴스
app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.is_development,
        workers=settings.WORKERS if not settings.is_development else 1,
    )

