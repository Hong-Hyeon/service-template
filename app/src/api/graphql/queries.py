"""
GraphQL Queries
"""

from typing import Optional
from uuid import UUID

import strawberry
from strawberry.types import Info

from .types import ExampleType, ExampleConnection, ExampleStatusType


@strawberry.type
class Query:
    """GraphQL Query Root"""

    @strawberry.field(description="예시 엔티티 조회")
    async def example(
        self,
        info: Info,
        id: UUID,
    ) -> Optional[ExampleType]:
        """ID로 예시 엔티티 조회"""
        service = await _get_service(info)
        entity = await service.get_by_id(id)

        if entity is None:
            return None

        return ExampleType.from_entity(entity)

    @strawberry.field(description="예시 엔티티 목록 조회")
    async def examples(
        self,
        info: Info,
        status: Optional[ExampleStatusType] = None,
        owner_id: Optional[UUID] = None,
        first: int = 20,
        offset: int = 0,
    ) -> ExampleConnection:
        """예시 엔티티 목록 조회"""
        service = await _get_service(info)

        from src.domain.entities.example import ExampleStatus

        if owner_id:
            items = await service.find_by_owner(
                owner_id=owner_id,
                limit=first,
                offset=offset,
            )
        elif status:
            items = await service.find_by_status(
                status=ExampleStatus(status.value),
                limit=first,
                offset=offset,
            )
        else:
            items = await service.find_by_status(
                status=ExampleStatus.ACTIVE,
                limit=first,
                offset=offset,
            )

        return ExampleConnection(
            items=[ExampleType.from_entity(item) for item in items],
            total_count=len(items),
            has_next_page=len(items) == first,
        )


async def _get_service(info: Info):
    """Context에서 서비스 가져오기"""
    from src.api.dependencies.services import get_example_service
    from src.api.dependencies.database import get_db

    # Request에서 DB 세션 가져오기
    request = info.context["request"]

    async for db in get_db():
        return await get_example_service(db)

