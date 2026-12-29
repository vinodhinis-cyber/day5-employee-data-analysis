import pytest
from rate_limit_retries import HTTPError, retry_llm_call


def test_429_retries_twice_then_succeeds():
    attempts = {"count": 0}
    messages = []

    def mock_call():
        attempts["count"] += 1

        if attempts["count"] <= 2:
            raise HTTPError(429)

        return "Success"

    result = retry_llm_call(
        mock_call,
        logger=messages.append,
        sleep=lambda seconds: None,
    )

    assert result == "Success"
    assert attempts["count"] == 3
    assert messages == [
        "Attempt 1 failed (429) -> wait 1 s",
        "Attempt 2 failed (429) -> wait 2 s",
    ]


@pytest.mark.parametrize("status_code", [400, 401])
def test_400_and_401_do_not_retry(status_code):
    attempts = {"count": 0}

    def mock_call():
        attempts["count"] += 1
        raise HTTPError(status_code)

    with pytest.raises(HTTPError):
        retry_llm_call(
            mock_call,
            sleep=lambda seconds: None,
        )

    assert attempts["count"] == 1
