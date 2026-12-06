from dataclasses import dataclass

from app.messaging.models import JobMessage


@dataclass(frozen=True)
class ConsumedJob:

    redis_message_id: str

    message: JobMessage