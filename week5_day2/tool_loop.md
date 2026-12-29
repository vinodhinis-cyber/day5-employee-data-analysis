
# Week 5 Day 2 - Task 2: The Tool Loop

## 1. Objective

Build a reusable tool-calling loop that:
- Sends a user question to an LLM interface.
- Processes requested tool calls.
- Executes the corresponding Python functions.
- Appends tool results to the conversation history.
- Continues until the LLM returns normal text.
- Stops after a maximum of 5 rounds.

## 2. Tools implemented

### get_order_status(order_id)
- When to use: When the user asks about an existing order's status or delivery estimate.
- Input: Order ID, such as ORD-1001.
- Returns: Order ID, current status, and estimated delivery.

### get_customer(customer_id)
- When to use: When the user asks for a customer's profile or contact information.
- Input: Customer ID, such as CUST-101.
- Returns: Customer ID, customer name, and email address.

### calculate_discount(amount, percent)
- When to use: When the user asks to calculate a percentage discount on an amount.
- Input: Amount and discount percentage.
- Returns: Original amount, discount percentage, discount amount, and final amount.

## 3. Tool loop implementation

The reusable function is:

`run_tool_loop(question, llm=mock_llm)`

The loop follows these steps:

1. Add the user question to the message list.
2. Call the LLM interface.
3. Check whether the response contains tool calls.
4. If tool calls exist, execute the requested Python functions.
5. Append each tool result to the message list.
6. Call the LLM interface again with the updated conversation.
7. Stop when normal assistant text is returned or the maximum of five rounds is reached.

The complete message list is printed at the end.

## 4. Five test questions

1. What is the status of order ORD-1001?
2. Show me the details of customer CUST-101.
3. Calculate a 15% discount on 2000.
4. Check order ORD-1002 and customer CUST-202.
5. What kinds of things can you help me with?

The fifth question does not require a tool call.

## 5. Example results

- ORD-1001: Shipped, expected tomorrow.
- CUST-101: Ravi Kumar, ravi@example.com.
- 15% discount on 2000: Discount = 300, final amount = 1700.
- ORD-1002: Processing, expected in 3 days.
- CUST-202: Priya Sharma, priya@example.com.
- General question: Answered without calling a tool.

## 6. Automated testing

Test command:

`python -m pytest .\week5_day2\test_tool_loop.py -v`

Result: **6 passed**

Tests cover:
- Order status lookup and unknown order.
- Customer lookup and unknown customer.
- Discount calculation.
- A question that requires no tool.
- Multiple tools in one round.
- Maximum five-round limit.

## 7. Bonus: Tool description improvement

Vague description:

"Gets information."

Improved description:

"Use this tool when the user asks about an existing order's status or delivery estimate. Requires an order ID. Returns the order ID, current status, and estimated delivery."

Specific descriptions help an LLM distinguish between tools and understand their inputs and outputs.

This is an illustrative before-and-after description improvement. Actual model selection using these descriptions has not been tested.

## 8. Execution limitation

This project currently uses a rule-based mock LLM (`mock_llm`) to demonstrate the tool loop.

The tool schemas and descriptions follow the function-calling format, but the mock selects tools using Python rules and regular expressions. It does not send requests to a live LLM.

A live API attempt was blocked by the account's API credit limit (429: no credits remaining).

## 9. Files submitted

- `tool_loop.py` - Tool definitions and reusable loop.
- `test_tool_loop.py` - Automated tests.
- `tool_loop.md` - Documentation.
- `tool_loop_conversations.txt` - Printed conversations for five questions.
