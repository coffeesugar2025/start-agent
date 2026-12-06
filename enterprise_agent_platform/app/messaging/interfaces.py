from typing import Protocol

from app.messaging.consumed import ConsumedJob
from app.messaging.models import JobMessage


class JobPublisher(Protocol):

    async def publish(
        self,
        message: JobMessage,
    ) -> str:
        ...


class JobConsumer(Protocol):

    async def consume(
        self,
        *,
        consumer_name: str,
        count: int = 10,
        block_ms: int = 5000,
    ) -> list[ConsumedJob]:
        ...

    async def acknowledge(
        self,
        message_id: str,
    ) -> None:
        ...