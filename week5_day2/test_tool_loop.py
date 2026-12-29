import json

from tool_loop import (
    MAX_ROUNDS,
    calculate_discount,
    get_customer,
    get_order_status,
    run_tool_loop,
)


def test_get_order_status():
    result = get_order_status("ORD-1001")
    assert result["status"] == "Shipped"

    missing = get_order_status("ORD-9999")
    assert "error" in missing


def test_get_customer():
    result = get_customer("CUST-101")
    assert result["name"] == "Ravi Kumar"

    missing = get_customer("CUST-999")
    assert "error" in missing


def test_calculate_discount():
    result = calculate_discount(2000, 15)
    assert result["discount_amount"] == 300
    assert result["final_amount"] == 1700


def test_no_tool_question(capsys):
    messages = run_tool_loop("What kinds of things can you help me with?")

    assert len(messages) == 2
    assert messages[-1]["role"] == "assistant"
    assert "tool_calls" not in messages[-1]
    assert not any(m["role"] == "tool" for m in messages)


def test_multiple_tools_in_one_round(capsys):
    messages = run_tool_loop("Check order ORD-1002 and customer CUST-202.")

    tool_messages = [message for message in messages if message["role"] == "tool"]

    assert len(tool_messages) == 2
    assert tool_messages[0]["name"] == "get_order_status"
    assert tool_messages[1]["name"] == "get_customer"


def test_maximum_five_rounds(capsys):
    calls_made = []

    def always_request_tool(messages, available_tools):
        calls_made.append(1)

        return {
            "content": None,
            "tool_calls": [
                {
                    "id": f"call_{len(calls_made)}",
                    "function": {
                        "name": "get_order_status",
                        "arguments": json.dumps({"order_id": "ORD-1001"}),
                    },
                }
            ],
        }

    messages = run_tool_loop(
        "Check order ORD-1001.",
        llm=always_request_tool,
    )

    assert len(calls_made) == MAX_ROUNDS == 5
    assert messages[-1]["role"] == "assistant"
    assert "maximum tool rounds reached" in messages[-1]["content"]
