"""
예시 Repository 구현

Domain Layer의 ExampleRepository 인터페이스를 구현합니다.
"""

from typing import Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.example import ExampleEntity, ExampleStatus
from src.domain.interfaces.repositories import ExampleRepository
from src.models.db.example_model import ExampleModel


class SQLAlchemyExampleRepository(ExampleRepository):
    """
    SQLAlchemy 기반 Repository 구현
    
    Domain Entity ↔ DB Model 변환을 담당합니다.
    """

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, id: UUID) -> Optional[ExampleEntity]:
        """ID로 엔티티 조회"""
        result = await self._session.execute(
            select(ExampleModel).where(ExampleModel.id == id)
        )
        db_model = result.scalar_one_or_none()

        if db_model is None:
            return None

        return self._to_entity(db_model)

    async def save(self, entity: ExampleEntity) -> ExampleEntity:
        """엔티티 저장 (생성 또는 수정)"""
        db_model = self._to_model(entity)

        # Merge (존재하면 업데이트, 없으면 생성)
        merged = await self._session.merge(db_model)
        await self._session.flush()

        return self._to_entity(merged)

    async def delete(self, id: UUID) -> bool:
        """엔티티 삭제"""
        result = await self._session.execute(
            select(ExampleModel).where(ExampleModel.id == id)
        )
        db_model = result.scalar_one_or_none()

        if db_model is None:
            return False

        await self._session.delete(db_model)
        await self._session.flush()
        return True

    async def exists(self, id: UUID) -> bool:
        """엔티티 존재 여부 확인"""
        result = await self._session.execute(
            select(func.count()).select_from(ExampleModel).where(ExampleModel.id == id)
        )
        count = result.scalar()
        return count > 0

    async def find_by_owner_id(
        self,
        owner_id: UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ExampleEntity]:
        """소유자 ID로 엔티티 목록 조회"""
        result = await self._session.execute(
            select(ExampleModel)
            .where(ExampleModel.owner_id == owner_id)
            .order_by(ExampleModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        db_models = result.scalars().all()

        return [self._to_entity(m) for m in db_models]

    async def find_by_status(
        self,
        status: ExampleStatus,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ExampleEntity]:
        """상태로 엔티티 목록 조회"""
        result = await self._session.execute(
            select(ExampleModel)
            .where(ExampleModel.status == status.value)
            .order_by(ExampleModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        db_models = result.scalars().all()

        return [self._to_entity(m) for m in db_models]

    async def count_by_owner_id(self, owner_id: UUID) -> int:
        """소유자 ID로 엔티티 수 조회"""
        result = await self._session.execute(
            select(func.count())
            .select_from(ExampleModel)
            .where(ExampleModel.owner_id == owner_id)
        )
        return result.scalar() or 0

    # ===================
    # Mapper Methods
    # ===================

    def _to_entity(self, db_model: ExampleModel) -> ExampleEntity:
        """DB Model → Domain Entity 변환"""
        return ExampleEntity(
            id=db_model.id,
            name=db_model.name,
            description=db_model.description,
            status=ExampleStatus(db_model.status),
            owner_id=db_model.owner_id,
            metadata=db_model.metadata or {},
            created_at=db_model.created_at,
            updated_at=db_model.updated_at,
        )

    def _to_model(self, entity: ExampleEntity) -> ExampleModel:
        """Domain Entity → DB Model 변환"""
        return ExampleModel(
            id=entity.id,
            name=entity.name,
            description=entity.description,
            status=entity.status.value,
            owner_id=entity.owner_id,
            metadata=entity.metadata,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

