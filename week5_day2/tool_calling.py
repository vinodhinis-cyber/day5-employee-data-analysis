import json

# Sample weather dictionary
WEATHER_DATA = {
    "chennai": {"temp_c": 31, "condition": "light rain"},
    "bengaluru": {"temp_c": 24, "condition": "cloudy"},
    "mumbai": {"temp_c": 29, "condition": "humid and clear"},
}


# Python function
def get_weather(city):
    data = WEATHER_DATA.get(city.lower())

    if data:
        return {"city": city, **data}

    return {"error": f"Weather data not found for {city}"}


# Tool schema
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather conditions for a city",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    }
]


def main():
    print("MODE: MOCK TOOL-CALLING DEMONSTRATION")

    # Simulated first LLM response
    simulated_tool_call = {
        "function": {
            "name": "get_weather",
            "arguments": '{"city": "Chennai"}',
        },
        "id": "call_mock_001",
    }

    func_name = simulated_tool_call["function"]["name"]
    raw_args = simulated_tool_call["function"]["arguments"]
    func_args = json.loads(raw_args)

    print(f"Tool requested: {func_name}({raw_args})")

    # Execute Python function
    result = get_weather(**func_args)

    # Append tool message
    messages = [
        {
            "role": "user",
            "content": "Is it raining in Chennai?",
        },
        {
            "role": "assistant",
            "tool_calls": [simulated_tool_call],
        },
        {
            "role": "tool",
            "tool_call_id": simulated_tool_call["id"],
            "content": json.dumps(result),
        },
    ]

    print("Tool message:", messages[-1]["content"])

    # Simulated second LLM response
    final_answer = (
        f"It is {result['temp_c']} C with "
        f"{result['condition']} in {result['city']}."
    )

    print("Final:", final_answer)


if __name__ == "__main__":
    main()
