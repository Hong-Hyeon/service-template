"""
ExampleEntity 단위 테스트
"""

import pytest
from uuid import uuid4

from src.domain.entities.example import ExampleEntity, ExampleStatus


class TestExampleEntity:
    """ExampleEntity 테스트"""

    def test_create_entity(self):
        """엔티티 생성 테스트"""
        # When
        entity = ExampleEntity.create(
            name="Test",
            description="Description",
            owner_id=uuid4(),
        )

        # Then
        assert entity.id is not None
        assert entity.name == "Test"
        assert entity.description == "Description"
        assert entity.status == ExampleStatus.DRAFT
        assert len(entity.domain_events) == 1  # ExampleCreatedEvent

    def test_activate_entity(self, sample_entity):
        """엔티티 활성화 테스트"""
        # Given
        entity = sample_entity
        entity._domain_events.clear()

        # When
        entity.activate()

        # Then
        assert entity.status == ExampleStatus.ACTIVE
        assert len(entity.domain_events) == 1

    def test_deactivate_entity(self, sample_entity):
        """엔티티 비활성화 테스트"""
        # Given
        entity = sample_entity
        entity.activate()

        # When
        entity.deactivate()

        # Then
        assert entity.status == ExampleStatus.INACTIVE

    def test_delete_entity(self, sample_entity):
        """엔티티 삭제 테스트"""
        # Given
        entity = sample_entity

        # When
        entity.delete()

        # Then
        assert entity.status == ExampleStatus.DELETED
        assert entity.is_deleted is True

    def test_cannot_activate_deleted_entity(self, sample_entity):
        """삭제된 엔티티는 활성화 불가"""
        # Given
        entity = sample_entity
        entity.delete()

        # When & Then
        with pytest.raises(ValueError, match="Cannot activate deleted"):
            entity.activate()

    def test_update_name(self, sample_entity):
        """이름 업데이트 테스트"""
        # Given
        entity = sample_entity
        old_name = entity.name

        # When
        entity.update_name("New Name")

        # Then
        assert entity.name == "New Name"
        assert entity.name != old_name

    def test_update_name_empty_raises_error(self, sample_entity):
        """빈 이름 업데이트 시 에러"""
        # Given
        entity = sample_entity

        # When & Then
        with pytest.raises(ValueError, match="cannot be empty"):
            entity.update_name("")

    def test_can_be_modified(self, sample_entity):
        """수정 가능 여부 테스트"""
        # Given
        entity = sample_entity

        # Then - DRAFT 상태
        assert entity.can_be_modified() is True

        # When - 삭제
        entity.delete()

        # Then - DELETED 상태
        assert entity.can_be_modified() is False

