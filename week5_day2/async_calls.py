import asyncio
import os
import time

from dotenv import load_dotenv
from openai import AsyncOpenAI
from tqdm.asyncio import tqdm as async_tqdm

load_dotenv()

# Mock mode avoids API charges during testing.
USE_MOCK = os.getenv("USE_MOCK", "true").lower() == "true"

CONCURRENCY_LIMIT = 3
semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)

client = None
TIMINGS = {}


QUESTIONS = [
    "What is Python?",
    "Explain machine learning.",
    "What is an LLM?",
    "Explain neural networks.",
    "What is tokenization?",
    "SIMULATED FAILURE: demonstrate error handling.",
    "What is async programming?",
    "Explain API rate limits.",
    "What is prompt engineering?",
    "Explain exponential backoff.",
]


async def ask(q):
    """Send one asynchronous LLM request."""
    start = time.perf_counter()

    try:
        async with semaphore:
            # Simulate one failed request.
            if q.startswith("SIMULATED FAILURE"):
                await asyncio.sleep(0.5)
                raise RuntimeError("Simulated request failure")

            if USE_MOCK:
                await asyncio.sleep(0.5)
                answer = f"Mock response for: {q}"
            else:
                response = await client.chat.completions.create(
                    model="gpt-4.1-mini",
                    messages=[{"role": "user", "content": q}],
                    max_tokens=100,
                )
                answer = response.choices[0].message.content

            return answer

    finally:
        TIMINGS[q] = time.perf_counter() - start


def print_table(title, questions, results):
    """Print question, status and execution time."""
    print(f"\n{title}")
    print("-" * 90)
    print(f"{'Question':<48} {'Status':<15} {'Time (s)':>10}")
    print("-" * 90)

    for question, result in zip(questions, results):
        status = "FAILED" if isinstance(result, BaseException) else "SUCCESS"
        elapsed = TIMINGS.get(question, 0)

        print(f"{question[:46]:<48} {status:<15} {elapsed:>10.2f}")

    print("-" * 90)


async def run_sequential():
    """Execute all questions one after another."""
    results = []
    TIMINGS.clear()

    start = time.perf_counter()

    for question in QUESTIONS:
        try:
            result = await ask(question)
        except Exception as error:
            result = error

        results.append(result)

    total_time = time.perf_counter() - start

    print_table("SEQUENTIAL EXECUTION", QUESTIONS, results)
    print(f"Sequential total time: {total_time:.2f} seconds")

    return total_time


async def run_parallel():
    """Execute requests concurrently with a progress bar."""
    TIMINGS.clear()

    tasks = [asyncio.create_task(ask(question)) for question in QUESTIONS]

    start = time.perf_counter()

    for future in async_tqdm.as_completed(
        tasks,
        total=len(tasks),
        desc="Parallel requests",
    ):
        try:
            await future
        except Exception:
            pass

    results = await asyncio.gather(
        *tasks,
        return_exceptions=True,
    )

    total_time = time.perf_counter() - start

    print_table("PARALLEL EXECUTION", QUESTIONS, results)
    print(f"Parallel total time: {total_time:.2f} seconds")

    return total_time


async def main():
    global client

    print("=" * 65)
    print("ASYNC AND PARALLEL LLM CALLS")
    print("=" * 65)

    if USE_MOCK:
        print("Mode: MOCK (no API charges)")
        await run_sequential()
        await run_parallel()
    else:
        print("Mode: LIVE OPENAI API")

        async with AsyncOpenAI() as api_client:
            client = api_client
            sequential_time = await run_sequential()
            parallel_time = await run_parallel()

            print("\nPERFORMANCE COMPARISON")
            print(f"Sequential: {sequential_time:.2f} seconds")
            print(f"Parallel:   {parallel_time:.2f} seconds")

            if parallel_time > 0:
                print(f"Speed improvement: " f"{sequential_time / parallel_time:.2f}x")


if __name__ == "__main__":
    asyncio.run(main())
