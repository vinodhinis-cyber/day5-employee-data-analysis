import json
import re

# --------------------------------------------------
# 1. Sample application data
# --------------------------------------------------

ORDERS = {
    "ORD-1001": {
        "order_id": "ORD-1001",
        "status": "Shipped",
        "delivery": "Expected tomorrow",
    },
    "ORD-1002": {
        "order_id": "ORD-1002",
        "status": "Processing",
        "delivery": "Expected in 3 days",
    },
}

CUSTOMERS = {
    "CUST-101": {
        "customer_id": "CUST-101",
        "name": "Ravi Kumar",
        "email": "ravi@example.com",
    },
    "CUST-202": {
        "customer_id": "CUST-202",
        "name": "Priya Sharma",
        "email": "priya@example.com",
    },
}


# --------------------------------------------------
# 2. Three Python tools
# --------------------------------------------------


def get_order_status(order_id):
    """Return order status and estimated delivery."""
    return ORDERS.get(
        order_id,
        {"error": f"Order {order_id} was not found"},
    )


def get_customer(customer_id):
    """Return customer profile information."""
    return CUSTOMERS.get(
        customer_id,
        {"error": f"Customer {customer_id} was not found"},
    )


def calculate_discount(amount, percent):
    """Calculate discount amount and final price."""
    discount = amount * percent / 100
    final_price = amount - discount

    return {
        "original_amount": round(amount, 2),
        "discount_percent": percent,
        "discount_amount": round(discount, 2),
        "final_amount": round(final_price, 2),
    }


# --------------------------------------------------
# 3. Tool descriptions and JSON schemas
# --------------------------------------------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": (
                "Use this tool when the user asks about an "
                "existing order's status or delivery estimate. "
                "Requires an order ID such as ORD-1001. "
                "Returns order ID, current status, and "
                "estimated delivery."
            ),
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": (
                "Use this tool when the user asks for a "
                "customer's profile or contact information. "
                "Requires a customer ID such as CUST-101. "
                "Returns customer ID, name, and email address."
            ),
            "parameters": {
                "type": "object",
                "properties": {"customer_id": {"type": "string"}},
                "required": ["customer_id"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_discount",
            "description": (
                "Use this tool when the user asks to calculate "
                "a percentage discount on a monetary amount. "
                "Requires amount and percent as numbers. "
                "Returns original amount, discount percentage, "
                "discount amount, and final amount."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "percent": {"type": "number"},
                },
                "required": ["amount", "percent"],
                "additionalProperties": False,
            },
        },
    },
]


# --------------------------------------------------
# 4. Map tool names to Python functions
# --------------------------------------------------

tool_functions = {
    "get_order_status": get_order_status,
    "get_customer": get_customer,
    "calculate_discount": calculate_discount,
}


# --------------------------------------------------
# 5. Mock LLM response
# --------------------------------------------------


def mock_llm(messages, available_tools):
    """
    Simulate an LLM selecting tools and returning
    a final text response after receiving tool results.
    """

    user_question = next(
        message["content"] for message in messages if message["role"] == "user"
    )

    tool_messages = [message for message in messages if message["role"] == "tool"]

    # If tool results exist, return final text.
    if tool_messages:
        results = []

        for message in tool_messages:
            result = json.loads(message["content"])
            results.append(f"{message['name']}: {json.dumps(result)}")

        return {
            "content": "Here are the results: " + "; ".join(results),
            "tool_calls": None,
        }

    # Otherwise, identify which tools are needed.
    calls = []

    order_match = re.search(
        r"ORD-\d+",
        user_question,
        re.IGNORECASE,
    )

    customer_match = re.search(
        r"CUST-\d+",
        user_question,
        re.IGNORECASE,
    )

    if order_match:
        calls.append(
            {
                "id": "call_order_001",
                "function": {
                    "name": "get_order_status",
                    "arguments": json.dumps({"order_id": order_match.group().upper()}),
                },
            }
        )

    if customer_match:
        calls.append(
            {
                "id": "call_customer_001",
                "function": {
                    "name": "get_customer",
                    "arguments": json.dumps(
                        {"customer_id": customer_match.group().upper()}
                    ),
                },
            }
        )

    if "%" in user_question:
        percent_match = re.search(
            r"(\d+(?:\.\d+)?)\s*%",
            user_question,
        )

        amount_match = re.search(
            r"(?:on|of)\s*(?:₹\s*)?([\d,]+(?:\.\d+)?)",
            user_question,
            re.IGNORECASE,
        )

        if percent_match and amount_match:
            amount = float(amount_match.group(1).replace(",", ""))
            percent = float(percent_match.group(1))

            calls.append(
                {
                    "id": "call_discount_001",
                    "function": {
                        "name": "calculate_discount",
                        "arguments": json.dumps(
                            {
                                "amount": amount,
                                "percent": percent,
                            }
                        ),
                    },
                }
            )

    if calls:
        return {
            "content": None,
            "tool_calls": calls,
        }

    return {
        "content": (
            "I can help check order status, retrieve customer "
            "details, and calculate discounts."
        ),
        "tool_calls": None,
    }


# --------------------------------------------------
# 6. Reusable tool loop (maximum 5 rounds)
# --------------------------------------------------

MAX_ROUNDS = 5


def run_tool_loop(question, llm=mock_llm):
    messages = [{"role": "user", "content": question}]

    for round_number in range(1, MAX_ROUNDS + 1):
        print(f"\nLLM round: {round_number}")

        response = llm(messages, tools)
        tool_calls = response.get("tool_calls")

        # Model returned normal text: stop the loop.
        if not tool_calls:
            messages.append(
                {
                    "role": "assistant",
                    "content": response["content"],
                }
            )
            break

        # Save the assistant tool-call request.
        messages.append(
            {
                "role": "assistant",
                "content": None,
                "tool_calls": tool_calls,
            }
        )

        # Execute every requested tool.
        for tool_call in tool_calls:
            function_name = tool_call["function"]["name"]
            arguments = json.loads(tool_call["function"]["arguments"])

            print(f"Executing: {function_name}({arguments})")

            function = tool_functions.get(function_name)

            if function is None:
                result = {"error": "Unknown tool"}
            else:
                result = function(**arguments)

            # Append the tool result to conversation history.
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "name": function_name,
                    "content": json.dumps(result),
                }
            )

    else:
        messages.append(
            {
                "role": "assistant",
                "content": "Stopped: maximum tool rounds reached.",
            }
        )

    # Print the complete conversation.
    print("\nFULL MESSAGE LIST")
    print(json.dumps(messages, indent=2))

    return messages


# --------------------------------------------------
# 7. Test five questions
# --------------------------------------------------

questions = [
    "What is the status of order ORD-1001?",
    "Show me the details of customer CUST-101.",
    "Calculate a 15% discount on 2000.",
    "Check order ORD-1002 and customer CUST-202.",
    "What kinds of things can you help me with?",
]


def main():
    print("WEEK 5 DAY 2 - TASK 2: THE TOOL LOOP")
    print("MODE: MOCK LLM DEMONSTRATION")

    for index, question in enumerate(questions, start=1):
        print("\n" + "=" * 60)
        print(f"QUESTION {index}: {question}")
        print("=" * 60)

        run_tool_loop(question)


if __name__ == "__main__":
    main()
