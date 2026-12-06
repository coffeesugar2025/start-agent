from redis.asyncio import Redis

from app.messaging.models import JobMessage


class RedisStreamPublisher:

    def __init__(
        self,
        redis: Redis,
        stream_name: str = "agent:jobs",
    ):
        self.redis = redis
        self.stream_name = stream_name

    async def publish(
        self,
        message: JobMessage,
    ) -> str:

        message_data = message.model_dump_json()

        message_id = await self.redis.xadd(
            self.stream_name,
            {
                "message": message_data,
                "event_id": str(message.event_id),
            },
        )

        return message_id

from redis.exceptions import ResponseError


class RedisStreamConsumer:

    def __init__(
        self,
        redis: Redis,
        stream_name: str = "agent:jobs",
        group_name: str = "agent-workers",
    ):
        self.redis = redis
        self.stream_name = stream_name
        self.group_name = group_name

    async def ensure_group(self) -> None:

        try:
            await self.redis.xgroup_create(
                name=self.stream_name,
                groupname=self.group_name,
                id="0",
                mkstream=True,
            )

        except ResponseError as exc:

            if "BUSYGROUP" not in str(exc):
                raise

from app.messaging.consumed import ConsumedJob
from app.messaging.models import JobMessage


class RedisStreamConsumer:

    def __init__(
        self,
        redis: Redis,
        stream_name: str = "agent:jobs",
        group_name: str = "agent-workers",
    ):
        self.redis = redis
        self.stream_name = stream_name
        self.group_name = group_name

    async def ensure_group(self) -> None:

        try:
            await self.redis.xgroup_create(
                name=self.stream_name,
                groupname=self.group_name,
                id="0",
                mkstream=True,
            )

        except ResponseError as exc:

            if "BUSYGROUP" not in str(exc):
                raise

    async def consume(
        self,
        *,
        consumer_name: str,
        count: int = 10,
        block_ms: int = 5000,
    ) -> list[ConsumedJob]:

        if count < 1:
            raise ValueError("count must be positive")

        if block_ms < 0:
            raise ValueError("block_ms cannot be negative")

        records = await self.redis.xreadgroup(
            groupname=self.group_name,
            consumername=consumer_name,
            streams={
                self.stream_name: ">"
            },
            count=count,
            block=block_ms,
        )

        jobs: list[ConsumedJob] = []

        for stream_name, messages in records:

            for message_id, fields in messages:

                raw_message = fields.get("message")

                if raw_message is None:
                    # 消息结构损坏，不能静默 ACK。
                    # 后续需要进入异常消息隔离流程。
                    continue

                message = JobMessage.model_validate_json(
                    raw_message
                )

                jobs.append(
                    ConsumedJob(
                        redis_message_id=message_id,
                        message=message,
                    )
                )

        return jobs

    async def acknowledge(
        self,
        message_id: str,
    ) -> None:

        await self.redis.xack(
            self.stream_name,
            self.group_name,
            message_id,
        )