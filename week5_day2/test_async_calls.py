import asyncio

import async_calls


def test_ten_questions_with_one_failure(monkeypatch):
    monkeypatch.setattr(async_calls, "USE_MOCK", True)

    async def run_test():
        results = await asyncio.gather(
            *(async_calls.ask(q) for q in async_calls.QUESTIONS),
            return_exceptions=True,
        )

        successful = [
            result for result in results if not isinstance(result, BaseException)
        ]

        failed = [result for result in results if isinstance(result, BaseException)]

        assert len(results) == 10
        assert len(successful) == 9
        assert len(failed) == 1

    asyncio.run(run_test())


def test_concurrency_limit_is_three():
    assert async_calls.CONCURRENCY_LIMIT == 3
    assert async_calls.semaphore._value == 3


def test_questions_count():
    assert len(async_calls.QUESTIONS) == 10
