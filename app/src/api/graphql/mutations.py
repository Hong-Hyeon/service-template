"""
GraphQL Mutations
"""

from uuid import UUID

import strawberry
from strawberry.types import Info

from .types import ExampleType, ExamplePayload, CreateExampleInput, UpdateExampleInput


@strawberry.type
class Mutation:
    """GraphQL Mutation Root"""

    @strawberry.mutation(description="예시 엔티티 생성")
    async def create_example(
        self,
        info: Info,
        input: CreateExampleInput,
    ) -> ExamplePayload:
        """예시 엔티티 생성"""
        try:
            service = await _get_service(info)
            entity = await service.create(
                name=input.name,
                description=input.description,
                owner_id=input.owner_id,
            )
            return ExamplePayload(example=ExampleType.from_entity(entity))

        except Exception as e:
            return ExamplePayload(errors=[str(e)])

    @strawberry.mutation(description="예시 엔티티 수정")
    async def update_example(
        self,
        info: Info,
        id: UUID,
        input: UpdateExampleInput,
    ) -> ExamplePayload:
        """예시 엔티티 수정"""
        try:
            service = await _get_service(info)
            entity = await service.update(
                entity_id=id,
                name=input.name,
                description=input.description,
            )
            return ExamplePayload(example=ExampleType.from_entity(entity))

        except Exception as e:
            return ExamplePayload(errors=[str(e)])

    @strawberry.mutation(description="예시 엔티티 활성화")
    async def activate_example(
        self,
        info: Info,
        id: UUID,
    ) -> ExamplePayload:
        """예시 엔티티 활성화"""
        try:
            service = await _get_service(info)
            entity = await service.activate(id)
            return ExamplePayload(example=ExampleType.from_entity(entity))

        except Exception as e:
            return ExamplePayload(errors=[str(e)])

    @strawberry.mutation(description="예시 엔티티 비활성화")
    async def deactivate_example(
        self,
        info: Info,
        id: UUID,
    ) -> ExamplePayload:
        """예시 엔티티 비활성화"""
        try:
            service = await _get_service(info)
            entity = await service.deactivate(id)
            return ExamplePayload(example=ExampleType.from_entity(entity))

        except Exception as e:
            return ExamplePayload(errors=[str(e)])

    @strawberry.mutation(description="예시 엔티티 삭제")
    async def delete_example(
        self,
        info: Info,
        id: UUID,
    ) -> ExamplePayload:
        """예시 엔티티 삭제"""
        try:
            service = await _get_service(info)
            await service.delete(id)
            return ExamplePayload()

        except Exception as e:
            return ExamplePayload(errors=[str(e)])


async def _get_service(info: Info):
    """Context에서 서비스 가져오기"""
    from src.api.dependencies.services import get_example_service
    from src.api.dependencies.database import get_db

    async for db in get_db():
        return await get_example_service(db)

