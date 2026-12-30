
# Week 5 Day 3 – Task 2: Conversation Memory

## Objective

Understand stateless LLM behavior and implement conversation memory by storing and sending the full message history with each request.

## 1. Stateless LLM Demonstration

Two independent requests are made without passing previous conversation history.

**Call 1**

User: My name is Arun.

**Call 2**

User: What is my name?

Expected behavior: Since the second request does not include the first request's history, the model should not know the name reliably.

Live verification is pending because the Gemini API returned HTTP 503 UNAVAILABLE.

## 2. Conversation Class

Implemented a `Conversation` class in `conversation_memory.py`.

The conversation uses this message format:

```json
[
    {
        "role": "system",
        "content": "You are a helpful assistant."
    },
    {
        "role": "user",
        "content": "My name is Arun."
    },
    {
        "role": "assistant",
        "content": "Hello Arun!"
    }
]
```

Supported roles:

- system
- user
- assistant

The program converts the assistant role to Gemini's `model` role when sending conversation history to the API.

## 3. Full Conversation History

The `send()` method:

1. Adds the user's message to the conversation.
2. Sends the full conversation history to Gemini.
3. Receives the assistant response.
4. Stores the assistant response.
5. Counts the tokens in the conversation history.

Six test prompts are prepared:

1. My name is Arun.
2. I work as a Python developer.
3. I am learning about large language models.
4. What is my name?
5. What programming language do I work with?
6. What am I learning about?

Live six-turn model responses and token counts are pending API availability.

## 4. Token Counting

The implementation uses Gemini's `count_tokens` API to count the conversation history after each successful turn, including the system instruction.

Actual six-turn token counts have not yet been obtained because the live API returned HTTP 503.

## 5. JSON Save and Load

Implemented:

- `save(filename)` – Saves the conversation messages to a JSON file.
- `load(filename)` – Loads the stored messages into a Conversation object.

Local verification succeeded.

Test file: `conversation_memory_test.json`

Verified message roles:

- system
- user
- assistant

Three messages were saved and loaded successfully.

## 6. Automated Tests

Command:

```powershell
python -m pytest .\week5_day3\test_conversation_memory.py -v
```

Result: **5 passed**

Tests verify:

1. System message initialization.
2. User and assistant message storage.
3. Gemini history conversion.
4. Conversation save and load.
5. Correct JSON role format.

## 7. Code Quality

- Python syntax compilation: Passed.
- Ruff: All checks passed.
- Black: Both files left unchanged.

## 8. Live API Limitation

The Gemini model `gemini-3.8-flash` returned HTTP 503 UNAVAILABLE because of temporary high demand.

Therefore:

- Conversation class and history handling are implemented.
- Local JSON persistence is verified.
- Automated tests passed.
- Stateless model behavior is not yet live-verified.
- Six-turn Gemini responses and token counts are pending.

No simulated responses or token counts are presented as actual Gemini results.
