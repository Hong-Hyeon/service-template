"""
Kafka Consumer

다른 서비스의 이벤트를 구독하고 처리합니다.
"""

import asyncio
import json
from typing import Awaitable, Callable, Optional

from aiokafka import AIOKafkaConsumer

from src.core.config import settings
from src.core.logging import logger


# 이벤트 핸들러 타입
EventHandler = Callable[[dict], Awaitable[None]]


class KafkaConsumer:
    """Kafka Consumer"""

    def __init__(
        self,
        topics: list[str],
        group_id: Optional[str] = None,
    ):
        self._topics = topics
        self._group_id = group_id or settings.KAFKA_CONSUMER_GROUP_ID
        self._consumer: Optional[AIOKafkaConsumer] = None
        self._handlers: dict[str, EventHandler] = {}
        self._running = False

    def register_handler(self, event_type: str, handler: EventHandler) -> None:
        """
        이벤트 핸들러 등록
        
        Args:
            event_type: 이벤트 타입 (예: "order.created")
            handler: 이벤트 처리 함수
        """
        self._handlers[event_type] = handler
        logger.info(f"Registered handler for event type: {event_type}")

    async def start(self) -> None:
        """Consumer 시작"""
        logger.info(
            "Starting Kafka Consumer...",
            topics=self._topics,
            group_id=self._group_id,
        )

        self._consumer = AIOKafkaConsumer(
            *self._topics,
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            group_id=self._group_id,
            auto_offset_reset="earliest",
            enable_auto_commit=False,
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            key_deserializer=lambda k: k.decode("utf-8") if k else None,
        )

        await self._consumer.start()
        self._running = True

        logger.info("Kafka Consumer started")

        # 백그라운드에서 메시지 소비 시작
        asyncio.create_task(self._consume_loop())

    async def stop(self) -> None:
        """Consumer 종료"""
        logger.info("Stopping Kafka Consumer...")
        self._running = False

        if self._consumer:
            await self._consumer.stop()
            self._consumer = None

        logger.info("Kafka Consumer stopped")

    async def _consume_loop(self) -> None:
        """메시지 소비 루프"""
        try:
            async for message in self._consumer:
                if not self._running:
                    break

                try:
                    await self._process_message(message)
                    await self._consumer.commit()

                except Exception as e:
                    logger.error(
                        "Error processing message",
                        topic=message.topic,
                        partition=message.partition,
                        offset=message.offset,
                        error=str(e),
                    )
                    # TODO: Dead Letter Queue로 전송

        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error("Consumer loop error", error=str(e))

    async def _process_message(self, message) -> None:
        """메시지 처리"""
        event_data = message.value
        event_type = event_data.get("event_type")

        logger.debug(
            "Processing message",
            topic=message.topic,
            event_type=event_type,
            partition=message.partition,
            offset=message.offset,
        )

        handler = self._handlers.get(event_type)

        if handler:
            await handler(event_data)
            logger.info(
                "Event processed",
                event_type=event_type,
                event_id=event_data.get("event_id"),
            )
        else:
            logger.warning(
                "No handler for event type",
                event_type=event_type,
            )

