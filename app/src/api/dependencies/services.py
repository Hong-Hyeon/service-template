"""
서비스 의존성

도메인 서비스 인스턴스를 생성하고 주입합니다.
"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.database import get_db
from src.domain.services.example_service import ExampleService, EventPublisher
from src.infrastructure.database.repositories.example_repository import SQLAlchemyExampleRepository
from src.infrastructure.messaging.producer import get_kafka_producer, KafkaProducer


class KafkaEventPublisher(EventPublisher):
    """Kafka 기반 이벤트 발행자"""

    def __init__(self, producer: KafkaProducer):
        self._producer = producer

    async def publish(self, event) -> None:
        await self._producer.publish(event)


async def get_example_service(
    db: AsyncSession = Depends(get_db),
) -> ExampleService:
    """
    ExampleService 의존성 주입
    
    Repository와 EventPublisher를 주입받아 Service 인스턴스를 생성합니다.
    """
    repository = SQLAlchemyExampleRepository(db)

    # Kafka Producer가 초기화되어 있으면 사용, 아니면 NoOp 발행자
    try:
        producer = get_kafka_producer()
        event_publisher = KafkaEventPublisher(producer)
    except RuntimeError:
        # Kafka가 없는 환경 (테스트 등)
        event_publisher = EventPublisher()

    return ExampleService(
        repository=repository,
        event_publisher=event_publisher,
    )

