import time

from tenacity import (
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential,
)


class HTTPError(Exception):
    """Simulated HTTP API error."""

    def __init__(self, status_code):
        self.status_code = status_code
        super().__init__(f"HTTP error {status_code}")


def is_retryable(exception):
    """Retry only for HTTP 429 and 5xx errors."""
    status_code = getattr(exception, "status_code", None)

    return status_code == 429 or (status_code is not None and 500 <= status_code <= 599)


def retry_llm_call(call_function, logger=print, sleep=time.sleep):
    """Execute an LLM call with exponential backoff."""

    def log_retry(retry_state):
        exception = retry_state.outcome.exception()
        attempt = retry_state.attempt_number
        wait_time = retry_state.next_action.sleep

        logger(
            f"Attempt {attempt} failed "
            f"({exception.status_code}) -> wait {wait_time:g} s"
        )

    @retry(
        wait=wait_exponential(min=1, max=20),
        stop=stop_after_attempt(5),
        retry=retry_if_exception(is_retryable),
        before_sleep=log_retry,
        sleep=sleep,
        reraise=True,
    )
    def wrapped_call():
        return call_function()

    return wrapped_call()


def mock_llm_call():
    """Fail twice with 429, then succeed."""
    mock_llm_call.attempts += 1

    if mock_llm_call.attempts <= 2:
        raise HTTPError(429)

    return "LLM response generated successfully!"


mock_llm_call.attempts = 0


def main():
    print("RATE LIMIT AND RETRY DEMONSTRATION")
    print("-" * 45)

    result = retry_llm_call(
        mock_llm_call,
        sleep=lambda seconds: None,
    )

    print(f"Attempt {mock_llm_call.attempts} succeeded")
    print(result)


if __name__ == "__main__":
    main()
