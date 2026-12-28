# Week 5 - Day 1 - Task 1

## OpenAI SDK vs Anthropic SDK

| Feature | OpenAI SDK | Anthropic SDK |
|---|---|---|
| Python package | openai | anthropic |
| Client | OpenAI() | Anthropic() |
| API method | chat.completions.create() | messages.create() |
| Model parameter | model | model |
| Input | messages | messages |
| System instruction | Inside messages | Separate system parameter |
| Maximum tokens | max_tokens | max_tokens |
| Response text | choices[0].message.content | content[0].text |
| Input token usage | prompt_tokens | input_tokens |
| Output token usage | completion_tokens | output_tokens |

## Observations

1. Both SDKs allow Python applications to communicate with Large Language Models.
2. OpenAI uses the Chat Completions API.
3. Anthropic uses the Messages API.
4. OpenAI supports system instructions inside the messages list.
5. Anthropic accepts system instructions separately.
6. Both SDKs provide token usage information.

## Execution Status

- OpenAI: Execution attempted; insufficient API credits.
- Anthropic: Execution pending; API credits required.
- Both SDK implementations: Prepared.