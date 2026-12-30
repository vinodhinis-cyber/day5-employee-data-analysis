import asyncio
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = "gemini-3.8-flash"

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None

ORDERS = {
    "1001": {"order_id": "1001", "status": "Shipped"},
    "1002": {"order_id": "1002", "status": "Processing"},
}

CUSTOMERS = {"5": {"customer_id": "5", "name": "Ravi Kumar"}}


def get_order_status(order_id: str):
    if not isinstance(order_id, str) or not order_id.strip():
        raise ValueError("Invalid order_id: a non-empty string is required")

    order_id = order_id.strip()

    if order_id not in ORDERS:
        raise ValueError(f"Order {order_id} not found")

    return ORDERS[order_id]


def get_customer(customer_id: str):
    if not isinstance(customer_id, str) or not customer_id.strip():
        raise ValueError("Invalid customer_id: a non-empty string is required")

    customer_id = customer_id.strip()

    if customer_id not in CUSTOMERS:
        raise ValueError(f"Customer {customer_id} not found")

    return CUSTOMERS[customer_id]


TOOL_FUNCTIONS = {
    "get_order_status": get_order_status,
    "get_customer": get_customer,
}


FUNCTIONS = [
    types.FunctionDeclaration(
        name="get_order_status",
        description="Get the status of an order using its order ID.",
        parameters_json_schema={
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
        },
    ),
    types.FunctionDeclaration(
        name="get_customer",
        description="Get customer details using the customer ID.",
        parameters_json_schema={
            "type": "object",
            "properties": {"customer_id": {"type": "string"}},
            "required": ["customer_id"],
        },
    ),
]

TOOLS = [types.Tool(function_declarations=FUNCTIONS)]


def execute_tool(tool_name, arguments):
    """Execute a tool and return its result or an error."""
    try:
        if tool_name not in TOOL_FUNCTIONS:
            raise ValueError(f"Unknown tool: {tool_name}")

        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a JSON object")

        result = TOOL_FUNCTIONS[tool_name](**arguments)
        return {"result": result}

    except Exception as error:
        return {"error": str(error)}


async def execute_tool_call(tool_call):
    """Execute a tool asynchronously and preserve its call ID."""
    call_id = tool_call.id
    tool_name = tool_call.name
    arguments = dict(tool_call.args or {})

    print(f"Executing {tool_name}: {arguments}")

    result = await asyncio.to_thread(execute_tool, tool_name, arguments)

    return {
        "id": call_id,
        "name": tool_name,
        "response": result,
    }


async def ask_gemini(question):
    """Request and execute multiple tools, then return results to Gemini."""
    if client is None:
        print("Gemini unavailable: GEMINI_API_KEY is missing.")
        return None

    print(f"\nUSER: {question}")

    response = await client.aio.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            tools=TOOLS,
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(mode="ANY")
            ),
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(disable=True)
            ),
        ),
    )

    history = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=question)],
        )
    ]

    round_number = 0

    while response.function_calls and round_number < 5:
        round_number += 1
        calls = response.function_calls

        print(f"\nTool calls in one round: {len(calls)}")

        history.append(response.candidates[0].content)

        results = await asyncio.gather(*(execute_tool_call(call) for call in calls))

        response_parts = []

        for result in results:
            print(
                f"tool_call_id={result['id']} "
                f"tool={result['name']} "
                f"result={json.dumps(result['response'])}"
            )

            response_parts.append(
                types.Part.from_function_response(
                    id=result["id"],
                    name=result["name"],
                    response=result["response"],
                )
            )

        history.append(types.Content(role="tool", parts=response_parts))

        response = await client.aio.models.generate_content(
            model=MODEL,
            contents=history,
            config=types.GenerateContentConfig(tools=TOOLS),
        )

    final_text = response.text or "Gemini returned no text response."
    print(f"\nASSISTANT (Gemini): {final_text}")
    return final_text


async def recover_from_error(tool_name, arguments, case_number):
    """Send a local tool error to Gemini and request a recovery response."""
    result = execute_tool(tool_name, arguments)

    print(f"\nERROR CASE {case_number}")
    print(f"Tool: {tool_name}")
    print(f"Arguments: {arguments}")
    print(f"Error result: {json.dumps(result)}")

    prompt = (
        "A tool execution failed. The tool result was: "
        f"{json.dumps(result)}. "
        "Respond helpfully to the user. "
        "If an order was not found, apologize and ask for a correct order ID. "
        "Do not claim that the operation succeeded."
    )

    if client is None:
        print(
            "ASSISTANT (local fallback, not Gemini): "
            "The request could not be completed because the tool returned "
            f"{result['error']}."
        )
        return

    try:
        response = await client.aio.models.generate_content(
            model=MODEL,
            contents=prompt,
        )
        print(f"ASSISTANT (Gemini): {response.text}")

    except Exception as error:
        print(f"Gemini API unavailable: {error}")
        print(
            "ASSISTANT (local fallback, not Gemini): "
            f"The tool returned {result['error']}."
        )


async def main():
    print("\n========== PARALLEL TOOL CALL DEMO ==========")

    try:
        await ask_gemini(
            "You must request all three tools in the same response: "
            "get_order_status for order 1001, get_order_status for order "
            "1002, and get_customer for customer 5. "
            "Do not answer until all three tool results are available."
        )
    except Exception as error:
        print(f"Gemini API unavailable: {error}")
        print("The parallel live demonstration is pending.")

    print("\n========== FOUR ERROR-HANDLING CASES ==========")

    error_cases = [
        ("get_order_status", {"order_id": "9999"}),
        ("get_order_status", {"order_id": ""}),
        ("delete_order", {"order_id": "1001"}),
        ("get_customer", {"customer_id": "999"}),
    ]

    for number, (tool_name, arguments) in enumerate(error_cases, start=1):
        await recover_from_error(tool_name, arguments, number)


if __name__ == "__main__":
    asyncio.run(main())
