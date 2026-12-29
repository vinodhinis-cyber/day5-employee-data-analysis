# Week 5 – Day 2 – Task 2: Async and Parallel Calls

## 1. Objective

Implement asynchronous LLM API calls using Python's `AsyncOpenAI`, `asyncio`, and concurrency control.

## 2. Concepts Covered

- **async/await:** Allows asynchronous operations without blocking the event loop.
- **AsyncOpenAI:** Provides asynchronous OpenAI API requests.
- **asyncio.gather():** Runs multiple asynchronous tasks concurrently and collects their results.
- **asyncio.Semaphore(3):** Restricts concurrent requests to a maximum of three.
- **return_exceptions=True:** Captures individual failures without cancelling successful results.
- **tqdm.asyncio:** Displays a progress bar for asynchronous tasks.

## 3. Implementation

Created `async_calls.py` with:

1. Ten sample questions.
2. An asynchronous `ask(q)` function.
3. Sequential execution of all questions.
4. Parallel execution using `asyncio.gather()`.
5. Concurrency control using `asyncio.Semaphore(3)`.
6. Error handling for one simulated failed request.
7. Execution time measurement using `time.perf_counter()`.
8. A question, status and execution time table.
9. A progress bar using `tqdm.asyncio`.

## 4. Execution Results

| Measurement | Result |
|---|---:|
| Number of questions | 10 |
| Sequential time | 5.07 seconds |
| Parallel time | 2.05 seconds |
| Successful requests | 9 |
| Failed requests | 1 |
| Concurrency limit | 3 |
| Progress bar | 10/10 |

Speed improvement: approximately 2.47x.

Note: Results were obtained using mock responses, not live OpenAI API requests.

## 5. Partial Failure Handling

One request was intentionally configured to fail.

The other nine requests completed successfully. The `return_exceptions=True` argument allowed the program to collect all results without losing successful responses.

## 6. Bonus Challenge

Implemented an asynchronous progress bar using `tqdm.asyncio.as_completed()`.

The progress bar successfully reached 10/10.

## 7. Conclusion

Asynchronous execution improved performance compared with sequential execution in the mock demonstration. Semaphore-based concurrency control limited the number of simultaneous requests to three, and individual failures were handled without stopping other tasks.