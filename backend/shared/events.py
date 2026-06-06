import json
import logging
from typing import Callable, Awaitable

import redis.asyncio as aioredis

logger = logging.getLogger(__name__)


class EventBus:
    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self._redis: aioredis.Redis | None = None

    async def connect(self) -> aioredis.Redis:
        if self._redis is None:
            self._redis = aioredis.from_url(self.redis_url)
        return self._redis

    async def publish(self, channel: str, event: dict) -> None:
        redis = await self.connect()
        message = json.dumps(event, default=str)
        await redis.publish(channel, message)
        logger.info("Published event %s: %s", channel, event.get("event"))

    async def subscribe(
        self, channel: str, callback: Callable[[dict], Awaitable[None]]
    ) -> None:
        redis = await self.connect()
        pubsub = redis.pubsub()
        await pubsub.subscribe(channel)
        logger.info("Subscribed to %s", channel)
        async for message in pubsub.listen():
            if message["type"] == "message":
                try:
                    data = json.loads(message["data"])
                    await callback(data)
                except Exception as e:
                    logger.error("Error processing event from %s: %s", channel, e)

    async def close(self) -> None:
        if self._redis:
            await self._redis.close()
