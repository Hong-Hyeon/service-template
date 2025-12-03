"""
Kafka Producer

도메인 이벤트를 Kafka로 발행합니다.
"""

import json
from typing import Optional

from aiokafka import AIOKafkaProducer

from src.core.config import settings
from src.core.logging import logger
from src.domain.events.base import DomainEvent


class KafkaProducer:
    """Kafka Producer 래퍼"""

    def __init__(self, producer: AIOKafkaProducer):
        self._producer = producer

    async def publish(self, event: DomainEvent) -> None:
        """
        도메인 이벤트 발행
        
        Args:
            event: 발행할 도메인 이벤트
        """
        topic = event.topic
        key = event.partition_key
        value = event.to_dict()

        try:
            await self._producer.send_and_wait(
                topic=topic,
                key=key.encode("utf-8"),
                value=json.dumps(value).encode("utf-8"),
            )

            logger.info(
                "Event published",
                topic=topic,
                event_type=event.event_type,
                event_id=str(event.event_id),
            )

        except Exception as e:
            logger.error(
                "Failed to publish event",
                topic=topic,
                event_type=event.event_type,
                error=str(e),
            )
            raise

    async def publish_raw(
        self,
        topic: str,
        key: str,
        value: dict,
    ) -> None:
        """
        Raw 메시지 발행
        
        Args:
            topic: Kafka 토픽
            key: 파티션 키
            value: 메시지 값
        """
        await self._producer.send_and_wait(
            topic=topic,
            key=key.encode("utf-8"),
            value=json.dumps(value).encode("utf-8"),
        )


# 싱글톤 프로듀서
_kafka_producer: Optional[KafkaProducer] = None


async def init_kafka_producer() -> KafkaProducer:
    """Kafka Producer 초기화"""
    global _kafka_producer

    logger.info(
        "Connecting to Kafka...",
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
    )

    producer = AIOKafkaProducer(
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        client_id=settings.APP_NAME,
        acks="all",  # 모든 복제본에 쓰기 완료 후 응답
        enable_idempotence=True,  # 멱등성 활성화
        max_batch_size=16384,
        linger_ms=10,
    )

    await producer.start()
    _kafka_producer = KafkaProducer(producer)

    logger.info("Kafka Producer connected")
    return _kafka_producer


async def close_kafka_producer() -> None:
    """Kafka Producer 종료"""
    global _kafka_producer

    if _kafka_producer:
        logger.info("Closing Kafka Producer...")
        await _kafka_producer._producer.stop()
        _kafka_producer = None
        logger.info("Kafka Producer closed")


def get_kafka_producer() -> KafkaProducer:
    """Kafka Producer 반환"""
    if _kafka_producer is None:
        raise RuntimeError("Kafka producer not initialized. Call init_kafka_producer() first.")
    return _kafka_producer

