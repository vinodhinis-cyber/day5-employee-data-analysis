import asyncio
from types import SimpleNamespace

from parallel_tools import (
    execute_tool,
    execute_tool_call,
)


def test_unknown_order_returns_error():
    result = execute_tool(
        "get_order_status",
        {"order_id": "9999"},
    )

    assert result == {"error": "Order 9999 not found"}


def test_missing_argument_returns_error():
    result = execute_tool("get_order_status", {})

    assert "error" in result
    assert "order_id" in result["error"]


def test_unknown_tool_returns_error():
    result = execute_tool(
        "delete_order",
        {"order_id": "1001"},
    )

    assert result == {"error": "Unknown tool: delete_order"}


def test_unknown_customer_returns_error():
    result = execute_tool(
        "get_customer",
        {"customer_id": "999"},
    )

    assert result == {"error": "Customer 999 not found"}


def test_successful_order_returns_result():
    result = execute_tool(
        "get_order_status",
        {"order_id": "1001"},
    )

    assert result == {
        "result": {
            "order_id": "1001",
            "status": "Shipped",
        }
    }


def test_parallel_tool_calls_preserve_ids():
    async def run_calls():
        calls = [
            SimpleNamespace(
                id="call-001",
                name="get_order_status",
                args={"order_id": "1001"},
            ),
            SimpleNamespace(
                id="call-002",
                name="get_order_status",
                args={"order_id": "1002"},
            ),
            SimpleNamespace(
                id="call-003",
                name="get_customer",
                args={"customer_id": "5"},
            ),
        ]

        return await asyncio.gather(*(execute_tool_call(call) for call in calls))

    results = asyncio.run(run_calls())

    assert len(results) == 3
    assert [result["id"] for result in results] == [
        "call-001",
        "call-002",
        "call-003",
    ]
    assert results[0]["response"]["result"]["status"] == "Shipped"
    assert results[1]["response"]["result"]["status"] == "Processing"
    assert results[2]["response"]["result"]["name"] == "Ravi Kumar"
