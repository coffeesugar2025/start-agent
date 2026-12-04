import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 3
    base_delay_seconds: float = 2
    max_delay_seconds: float = 60
    jitter_ratio: float = 0.2

    def calculate_delay(
        self,
        failed_attempt_no: int,
    ) -> float:
        delay = min(
            self.base_delay_seconds
            * (2 ** (failed_attempt_no - 1)),
            self.max_delay_seconds,
        )

        jitter = delay * self.jitter_ratio

        return max(
            0,
            random.uniform(
                delay - jitter,
                delay + jitter,
            ),
        )

    def next_retry_at(
        self,
        failed_attempt_no: int,
    ) -> datetime:
        delay = self.calculate_delay(failed_attempt_no)

        return (
            datetime.now(timezone.utc)
            + timedelta(seconds=delay)
        )

    def should_retry(
        self,
        retryable: bool,
        failed_attempt_no: int,
    ) -> bool:
        return (
            retryable
            and failed_attempt_no < self.max_attempts
        )