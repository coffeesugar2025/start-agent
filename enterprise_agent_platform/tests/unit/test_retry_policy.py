from app.runtime.retry_policy import RetryPolicy


def test_retry_when_transient_error():
    policy = RetryPolicy(max_attempts=3)

    assert policy.should_retry(
        retryable=True,
        failed_attempt_no=1,
    )


def test_retry_second_attempt():
    policy = RetryPolicy(max_attempts=3)

    assert policy.should_retry(
        retryable=True,
        failed_attempt_no=2,
    )


def test_no_retry_after_max_attempts():
    policy = RetryPolicy(max_attempts=3)

    assert not policy.should_retry(
        retryable=True,
        failed_attempt_no=3,
    )


def test_no_retry_for_permanent_error():
    policy = RetryPolicy(max_attempts=3)

    assert not policy.should_retry(
        retryable=False,
        failed_attempt_no=1,
    )


def test_backoff_delay_is_capped():
    policy = RetryPolicy(
        max_attempts=10,
        base_delay_seconds=2,
        max_delay_seconds=10,
        jitter_ratio=0,
    )

    assert policy.calculate_delay(1) == 2
    assert policy.calculate_delay(2) == 4
    assert policy.calculate_delay(3) == 8
    assert policy.calculate_delay(4) == 10