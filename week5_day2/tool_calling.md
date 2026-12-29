# Week 5 Day 2 - Task 3: First Tool Call

## Objective

Understand how an LLM requests a tool and how a Python application executes the requested function.

## Concepts

1. **Tool schema:** Describes the function name, purpose, and JSON input parameters.
2. **tool_calls:** The response field used by the model to request a function.
3. **Tool message:** Contains the function execution result and the tool call ID.
4. **Second LLM call:** Uses the tool result to generate a final natural-language answer.

## Implementation

- Created `get_weather(city)` using a sample weather dictionary.
- Defined the `get_weather` function tool schema.
- Created a simulated tool-call response for Chennai.
- Parsed the function arguments using JSON.
- Executed the Python weather function.
- Created a tool message containing the result.
- Generated a simulated final answer.

## Expected mock output

```text
Tool requested: get_weather({"city": "Chennai"})
Tool message: {"city": "Chennai", "temp_c": 31, "condition": "light rain"}
Final: It is 31 C with light rain in Chennai.
```

## Why doesn't the model execute the function itself?

The model selects a tool and generates its arguments. The application executes the Python function because the model does not directly run code in the application's environment. The application then sends the result back to the model, which can use it to produce a final answer.

## Testing

Three automated tests passed:

- Chennai weather function.
- Unknown-city handling.
- Tool schema and argument parsing.

## Execution limitation

This is a **mock tool-calling demonstration**.

A live OpenAI API request was attempted but returned `429 - no credits remaining`.

The tool request and final answer are simulated. The Python function, schema, argument parsing, and application-side tool message structure were tested. Actual model-generated tool calls and a second live LLM response have not been verified.

## Conclusion

The mock implementation demonstrates the application-side tool-calling workflow. A live model integration is still required to verify the complete tool-calling cycle.
