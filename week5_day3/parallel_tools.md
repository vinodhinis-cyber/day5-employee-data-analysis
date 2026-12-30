
# Week 5 Day 3 – Task 1: Parallel Tools and Error Handling

## Objective

Implement parallel tool execution using `asyncio.gather`, preserve tool call IDs, handle tool errors, and return error information for model recovery.

## Tools Implemented

1. `get_order_status(order_id)` – Returns order status.
2. `get_customer(customer_id)` – Returns customer details.

## Sample Data

| ID | Type | Details |
|---|---|---|
| 1001 | Order | Shipped |
| 1002 | Order | Processing |
| 5 | Customer | Ravi Kumar |

## Parallel Tool Execution

The program uses `asyncio.gather()` to execute independent tool calls concurrently.

Each result retains its original `tool_call_id`, tool name, and response.

Expected successful tool calls:

- Order 1001
- Order 1002
- Customer 5

Expected number of tool calls in one round: 3.

## Error Handling

The `execute_tool()` function catches exceptions and returns error information as a dictionary.

### Four tested error cases

| Test | Input | Expected error |
|---|---|---|
| Unknown order | Order 9999 | Order 9999 not found |
| Invalid argument | Empty order ID | Invalid order_id |
| Unknown tool | delete_order | Unknown tool: delete_order |
| Unknown customer | Customer 999 | Customer 999 not found |

Example error result:

```json
{"error": "Order 9999 not found"}
```

The error result is sent to Gemini with instructions to respond helpfully and request corrected information.

## Test Results

Command:

```powershell
python -m pytest .\week5_day3\test_parallel_tools.py -v
```

Result: **6 passed**

Tests cover:

- Unknown order handling.
- Missing argument handling.
- Unknown tool handling.
- Unknown customer handling.
- Successful order lookup.
- Parallel execution and tool call ID preservation.

## Live API Verification

The Gemini API key was loaded successfully from `.env`.

The selected model returned HTTP 503 UNAVAILABLE during testing because of temporary high demand.

Therefore:

- Local tool execution and error handling were verified.
- The live three-tool Gemini demonstration remains pending.
- Live Gemini recovery responses remain pending.
- Local fallback messages are explicitly labelled and are not presented as Gemini responses.

## Key Concepts Learned

- `asyncio.gather()` – Runs independent asynchronous tasks concurrently.
- `tool_call_id` – Identifies the corresponding tool request and result.
- Error-as-tool-result – Returns an error dictionary instead of crashing the application.
- Graceful error handling – Keeps the program running when a tool or API request fails.
