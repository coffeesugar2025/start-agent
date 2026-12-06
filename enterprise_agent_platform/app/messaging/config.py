from dataclasses import dataclass


@dataclass(frozen=True)
class QueueConfig:

    stream_name: str = "agent:jobs"

    consumer_group: str = "agent-workers"

    default_batch_size: int = 10

    default_block_ms: int = 5000