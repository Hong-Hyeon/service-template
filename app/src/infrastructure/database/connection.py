"""
데이터베이스 연결 설정

SQLAlchemy async를 사용한 PostgreSQL 연결을 관리합니다.
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from src.core.config import settings
from src.core.logging import logger


class Base(DeclarativeBase):
    """SQLAlchemy 모델 기본 클래스"""

    pass


# 엔진 생성
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,
)

# 세션 팩토리
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    데이터베이스 세션 의존성
    
    FastAPI의 Depends에서 사용합니다.
    
    Yields:
        AsyncSession: 데이터베이스 세션
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """데이터베이스 초기화 (테이블 생성)"""
    logger.info("Initializing database...")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("Database initialized")


async def close_db() -> None:
    """데이터베이스 연결 종료"""
    logger.info("Closing database connection...")
    await engine.dispose()
    logger.info("Database connection closed")

