"""
예시 도메인 서비스

비즈니스 로직을 처리하는 서비스 클래스입니다.
실제 프로젝트에서는 이 파일을 참고하여 도메인 서비스를 작성하세요.
"""

from typing import Optional
from uuid import UUID

from src.core.logging import logger
from src.core.exceptions import EntityNotFoundError, BusinessRuleViolationError
from src.domain.entities.example import ExampleEntity, ExampleStatus
from src.domain.events.base import DomainEvent
from src.domain.interfaces.repositories import ExampleRepository


class ExampleService:
    """
    예시 도메인 서비스
    
    비즈니스 로직을 캡슐화하고, Repository와 이벤트 발행을 조율합니다.
    """

    def __init__(
        self,
        repository: ExampleRepository,
        event_publisher: "EventPublisher",
    ):
        self._repository = repository
        self._event_publisher = event_publisher

    # ===================
    # Query Methods
    # ===================

    async def get_by_id(self, entity_id: UUID) -> Optional[ExampleEntity]:
        """ID로 엔티티 조회"""
        return await self._repository.get_by_id(entity_id)

    async def get_by_id_or_raise(self, entity_id: UUID) -> ExampleEntity:
        """ID로 엔티티 조회 (없으면 예외)"""
        entity = await self._repository.get_by_id(entity_id)
        if not entity:
            raise EntityNotFoundError("ExampleEntity", str(entity_id))
        return entity

    async def find_by_owner(
        self,
        owner_id: UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ExampleEntity]:
        """소유자 ID로 엔티티 목록 조회"""
        return await self._repository.find_by_owner_id(
            owner_id=owner_id,
            limit=limit,
            offset=offset,
        )

    async def find_by_status(
        self,
        status: ExampleStatus,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ExampleEntity]:
        """상태로 엔티티 목록 조회"""
        return await self._repository.find_by_status(
            status=status,
            limit=limit,
            offset=offset,
        )

    # ===================
    # Command Methods
    # ===================

    async def create(
        self,
        name: str,
        description: Optional[str] = None,
        owner_id: Optional[UUID] = None,
        metadata: Optional[dict] = None,
    ) -> ExampleEntity:
        """
        새 엔티티 생성
        
        Args:
            name: 엔티티 이름
            description: 설명 (선택)
            owner_id: 소유자 ID (선택)
            metadata: 메타데이터 (선택)
            
        Returns:
            생성된 엔티티
        """
        # 비즈니스 규칙 검증
        if not name or not name.strip():
            raise BusinessRuleViolationError(
                message="Name is required",
                rule="name_required",
            )

        # 엔티티 생성 (Factory Method 사용)
        entity = ExampleEntity.create(
            name=name.strip(),
            description=description,
            owner_id=owner_id,
            metadata=metadata,
        )

        # 저장
        saved_entity = await self._repository.save(entity)

        # 도메인 이벤트 발행
        await self._publish_events(saved_entity)

        logger.info(
            "Entity created",
            entity_id=str(saved_entity.id),
            name=saved_entity.name,
        )

        return saved_entity

    async def update(
        self,
        entity_id: UUID,
        name: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> ExampleEntity:
        """
        엔티티 수정
        
        Args:
            entity_id: 엔티티 ID
            name: 새 이름 (선택)
            description: 새 설명 (선택)
            metadata: 새 메타데이터 (선택)
            
        Returns:
            수정된 엔티티
        """
        # 엔티티 조회
        entity = await self.get_by_id_or_raise(entity_id)

        # 수정 가능 여부 확인
        if not entity.can_be_modified():
            raise BusinessRuleViolationError(
                message="Entity cannot be modified",
                rule="entity_not_modifiable",
                details={"status": entity.status.value},
            )

        # 필드 업데이트
        if name is not None:
            entity.update_name(name)

        if description is not None:
            entity.update_description(description)

        if metadata is not None:
            for key, value in metadata.items():
                entity.update_metadata(key, value)

        # 저장
        saved_entity = await self._repository.save(entity)

        # 도메인 이벤트 발행
        await self._publish_events(saved_entity)

        logger.info(
            "Entity updated",
            entity_id=str(saved_entity.id),
        )

        return saved_entity

    async def activate(self, entity_id: UUID) -> ExampleEntity:
        """엔티티 활성화"""
        entity = await self.get_by_id_or_raise(entity_id)
        entity.activate()

        saved_entity = await self._repository.save(entity)
        await self._publish_events(saved_entity)

        logger.info("Entity activated", entity_id=str(entity_id))
        return saved_entity

    async def deactivate(self, entity_id: UUID) -> ExampleEntity:
        """엔티티 비활성화"""
        entity = await self.get_by_id_or_raise(entity_id)
        entity.deactivate()

        saved_entity = await self._repository.save(entity)
        await self._publish_events(saved_entity)

        logger.info("Entity deactivated", entity_id=str(entity_id))
        return saved_entity

    async def delete(self, entity_id: UUID) -> bool:
        """엔티티 삭제 (소프트 삭제)"""
        entity = await self.get_by_id_or_raise(entity_id)
        entity.delete()

        await self._repository.save(entity)
        await self._publish_events(entity)

        logger.info("Entity deleted", entity_id=str(entity_id))
        return True

    # ===================
    # Private Methods
    # ===================

    async def _publish_events(self, entity: ExampleEntity) -> None:
        """도메인 이벤트 발행"""
        events = entity.clear_domain_events()
        for event in events:
            await self._event_publisher.publish(event)


# Event Publisher 타입 (Infrastructure에서 구현)
class EventPublisher:
    """이벤트 발행 인터페이스"""

    async def publish(self, event: DomainEvent) -> None:
        pass

