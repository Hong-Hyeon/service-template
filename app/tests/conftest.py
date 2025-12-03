"""
pytest 공통 fixtures
"""

import asyncio
from typing import AsyncGenerator
from uuid import uuid4

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from src.main import app
from src.infrastructure.database.connection import Base
from src.domain.entities.example import ExampleEntity, ExampleStatus


# ===================
# Event Loop
# ===================


@pytest.fixture(scope="session")
def event_loop():
    """이벤트 루프"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# ===================
# Database
# ===================


@pytest.fixture(scope="session")
async def test_engine():
    """테스트용 DB 엔진 (SQLite)"""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    await engine.dispose()


@pytest.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """테스트용 DB 세션 (각 테스트마다 롤백)"""
    session_maker = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with session_maker() as session:
        yield session
        await session.rollback()


# ===================
# HTTP Client
# ===================


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """테스트용 HTTP 클라이언트"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


# ===================
# Sample Data
# ===================


@pytest.fixture
def sample_entity() -> ExampleEntity:
    """샘플 엔티티"""
    return ExampleEntity.create(
        name="Test Entity",
        description="Test description",
        owner_id=uuid4(),
    )


@pytest.fixture
def sample_entity_data() -> dict:
    """샘플 엔티티 데이터"""
    return {
        "name": "Test Entity",
        "description": "Test description",
        "metadata": {"key": "value"},
    }

