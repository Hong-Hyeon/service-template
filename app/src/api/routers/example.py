"""
예시 API 라우터

실제 프로젝트에서는 이 파일을 참고하여 도메인별 라우터를 작성하세요.
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from src.api.dependencies.services import get_example_service
from src.domain.entities.example import ExampleStatus
from src.domain.services.example_service import ExampleService
from src.models.schemas.common import PaginationParams, SuccessResponse
from src.models.schemas.example import (
    ExampleCreate,
    ExampleUpdate,
    ExampleResponse,
    ExampleListResponse,
)


router = APIRouter(prefix="/examples", tags=["Examples"])


@router.post(
    "",
    response_model=ExampleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="엔티티 생성",
    description="새로운 예시 엔티티를 생성합니다.",
)
async def create_example(
    data: ExampleCreate,
    service: ExampleService = Depends(get_example_service),
) -> ExampleResponse:
    """예시 엔티티 생성"""
    entity = await service.create(
        name=data.name,
        description=data.description,
        owner_id=data.owner_id,
        metadata=data.metadata,
    )
    return ExampleResponse.from_entity(entity)


@router.get(
    "",
    response_model=ExampleListResponse,
    summary="엔티티 목록 조회",
    description="예시 엔티티 목록을 조회합니다.",
)
async def list_examples(
    status_filter: Optional[ExampleStatus] = Query(None, alias="status"),
    owner_id: Optional[UUID] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    service: ExampleService = Depends(get_example_service),
) -> ExampleListResponse:
    """예시 엔티티 목록 조회"""
    pagination = PaginationParams(page=page, size=size)

    if owner_id:
        items = await service.find_by_owner(
            owner_id=owner_id,
            limit=pagination.limit,
            offset=pagination.offset,
        )
    elif status_filter:
        items = await service.find_by_status(
            status=status_filter,
            limit=pagination.limit,
            offset=pagination.offset,
        )
    else:
        items = await service.find_by_status(
            status=ExampleStatus.ACTIVE,
            limit=pagination.limit,
            offset=pagination.offset,
        )

    return ExampleListResponse(
        items=[ExampleResponse.from_entity(item) for item in items],
        total=len(items),  # TODO: 실제 total count 조회
        page=page,
        size=size,
        pages=1,  # TODO: 실제 pages 계산
    )


@router.get(
    "/{example_id}",
    response_model=ExampleResponse,
    summary="엔티티 조회",
    description="ID로 예시 엔티티를 조회합니다.",
)
async def get_example(
    example_id: UUID,
    service: ExampleService = Depends(get_example_service),
) -> ExampleResponse:
    """예시 엔티티 조회"""
    entity = await service.get_by_id_or_raise(example_id)
    return ExampleResponse.from_entity(entity)


@router.patch(
    "/{example_id}",
    response_model=ExampleResponse,
    summary="엔티티 수정",
    description="예시 엔티티를 수정합니다.",
)
async def update_example(
    example_id: UUID,
    data: ExampleUpdate,
    service: ExampleService = Depends(get_example_service),
) -> ExampleResponse:
    """예시 엔티티 수정"""
    entity = await service.update(
        entity_id=example_id,
        name=data.name,
        description=data.description,
        metadata=data.metadata,
    )
    return ExampleResponse.from_entity(entity)


@router.post(
    "/{example_id}/activate",
    response_model=ExampleResponse,
    summary="엔티티 활성화",
    description="예시 엔티티를 활성화합니다.",
)
async def activate_example(
    example_id: UUID,
    service: ExampleService = Depends(get_example_service),
) -> ExampleResponse:
    """예시 엔티티 활성화"""
    entity = await service.activate(example_id)
    return ExampleResponse.from_entity(entity)


@router.post(
    "/{example_id}/deactivate",
    response_model=ExampleResponse,
    summary="엔티티 비활성화",
    description="예시 엔티티를 비활성화합니다.",
)
async def deactivate_example(
    example_id: UUID,
    service: ExampleService = Depends(get_example_service),
) -> ExampleResponse:
    """예시 엔티티 비활성화"""
    entity = await service.deactivate(example_id)
    return ExampleResponse.from_entity(entity)


@router.delete(
    "/{example_id}",
    response_model=SuccessResponse,
    summary="엔티티 삭제",
    description="예시 엔티티를 삭제합니다 (소프트 삭제).",
)
async def delete_example(
    example_id: UUID,
    service: ExampleService = Depends(get_example_service),
) -> SuccessResponse:
    """예시 엔티티 삭제"""
    await service.delete(example_id)
    return SuccessResponse(message=f"Example {example_id} deleted")

