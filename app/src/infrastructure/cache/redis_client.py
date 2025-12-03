"""
Redis 클라이언트

캐싱, 세션 관리, 분산 락 등에 사용합니다.
"""

import json
from typing import Any, Optional

import redis.asyncio as redis
from redis.asyncio import Redis

from src.core.config import settings
from src.core.logging import logger


class RedisClient:
    """Redis 클라이언트 래퍼"""

    def __init__(self, client: Redis):
        self._client = client

    # ===================
    # Basic Operations
    # ===================

    async def get(self, key: str) -> Optional[str]:
        """값 조회"""
        return await self._client.get(key)

    async def set(
        self,
        key: str,
        value: str,
        expire: Optional[int] = None,
    ) -> bool:
        """값 저장"""
        return await self._client.set(key, value, ex=expire)

    async def delete(self, key: str) -> int:
        """키 삭제"""
        return await self._client.delete(key)

    async def exists(self, key: str) -> bool:
        """키 존재 여부"""
        return await self._client.exists(key) > 0

    async def expire(self, key: str, seconds: int) -> bool:
        """TTL 설정"""
        return await self._client.expire(key, seconds)

    async def ttl(self, key: str) -> int:
        """TTL 조회"""
        return await self._client.ttl(key)

    # ===================
    # JSON Operations
    # ===================

    async def get_json(self, key: str) -> Optional[Any]:
        """JSON 값 조회"""
        value = await self.get(key)
        if value is None:
            return None
        return json.loads(value)

    async def set_json(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None,
    ) -> bool:
        """JSON 값 저장"""
        return await self.set(key, json.dumps(value), expire)

    # ===================
    # Hash Operations
    # ===================

    async def hget(self, name: str, key: str) -> Optional[str]:
        """해시 필드 조회"""
        return await self._client.hget(name, key)

    async def hset(self, name: str, key: str, value: str) -> int:
        """해시 필드 저장"""
        return await self._client.hset(name, key, value)

    async def hgetall(self, name: str) -> dict[str, str]:
        """해시 전체 조회"""
        return await self._client.hgetall(name)

    async def hdel(self, name: str, *keys: str) -> int:
        """해시 필드 삭제"""
        return await self._client.hdel(name, *keys)

    # ===================
    # List Operations
    # ===================

    async def lpush(self, name: str, *values: str) -> int:
        """리스트 앞에 추가"""
        return await self._client.lpush(name, *values)

    async def rpush(self, name: str, *values: str) -> int:
        """리스트 뒤에 추가"""
        return await self._client.rpush(name, *values)

    async def lpop(self, name: str) -> Optional[str]:
        """리스트 앞에서 제거"""
        return await self._client.lpop(name)

    async def rpop(self, name: str) -> Optional[str]:
        """리스트 뒤에서 제거"""
        return await self._client.rpop(name)

    async def lrange(self, name: str, start: int, end: int) -> list[str]:
        """리스트 범위 조회"""
        return await self._client.lrange(name, start, end)

    async def llen(self, name: str) -> int:
        """리스트 길이"""
        return await self._client.llen(name)

    # ===================
    # Pub/Sub Operations
    # ===================

    async def publish(self, channel: str, message: str) -> int:
        """메시지 발행"""
        return await self._client.publish(channel, message)

    # ===================
    # Utility
    # ===================

    async def ping(self) -> bool:
        """연결 확인"""
        try:
            return await self._client.ping()
        except Exception:
            return False

    async def info(self) -> dict:
        """서버 정보"""
        return await self._client.info()

    async def flushdb(self) -> bool:
        """현재 DB 초기화 (주의!)"""
        return await self._client.flushdb()


# 싱글톤 클라이언트
_redis_client: Optional[RedisClient] = None


async def init_redis() -> RedisClient:
    """Redis 연결 초기화"""
    global _redis_client

    logger.info("Connecting to Redis...", url=settings.REDIS_URL)

    client = redis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
        max_connections=settings.REDIS_MAX_CONNECTIONS,
    )

    _redis_client = RedisClient(client)

    # 연결 테스트
    if await _redis_client.ping():
        logger.info("Redis connected")
    else:
        logger.warning("Redis ping failed")

    return _redis_client


async def close_redis() -> None:
    """Redis 연결 종료"""
    global _redis_client

    if _redis_client:
        logger.info("Closing Redis connection...")
        await _redis_client._client.close()
        _redis_client = None
        logger.info("Redis connection closed")


def get_redis_client() -> RedisClient:
    """Redis 클라이언트 반환"""
    if _redis_client is None:
        raise RuntimeError("Redis client not initialized. Call init_redis() first.")
    return _redis_client

