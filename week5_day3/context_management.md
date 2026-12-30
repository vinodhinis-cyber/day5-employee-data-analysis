# Week 5 Day 3 - Task 1: Context Management

## Objective

Implement context management for an LLM application using:
- Sliding window
- Conversation summarisation
- Token budget management

## 1. Sliding Window

The conversation keeps the system prompt and the latest five conversation turns.

Older messages are removed from the active history when the window limit is exceeded. This helps control context size.

## 2. Conversation Summarisation

When conversation history exceeds 2,000 tokens:
- Older messages are selected for summarisation.
- Important customer information is extracted and preserved.
- The summary is retained as context.
- Recent conversation messages remain available.

The offline summariser preserves important facts such as customer names and order IDs.

## 3. Token Budget

| Component | Token Budget |
|---|---:|
| System prompt | 500 |
| Conversation history | 3,000 |
| Context summary | 2,000 |
| Output | 1,000 |

The application checks token usage against the configured budgets before API calls.

## 4. 20-Turn Conversation Demonstration

The application was executed in offline mode for 20 conversation turns.

Test information:
- Customer name: Arun
- Order ID: ORD-2045

Final results:
- Conversation turns completed: 20
- Recent messages retained: 10 (five turns)
- History tokens after trimming:1,090
- Summary tokens: 14
- Customer name preserved: True
- Order ID preserved: True

The demonstration output was saved as `context_management_conversation.json`.
## 5. Automated Tests

Seven tests passed:

1. Sliding window retains the latest five turns.
2. Summarisation preserves important facts.
3. Summarisation reduces conversation history.
4. Valid token budgets are accepted.
5. Excessive history budget is rejected.
6. Token estimation returns a positive count.
7. Empty text returns zero tokens.

## 6. Code Quality Checks

- Python compilation: Passed
- Ruff: Passed
- Black: Passed
- Pytest: 7 passed

## 7. Files

- `context_management.py` - Main implementation
- `test_context_management.py` - Automated tests
- `context_management.md` - Task documentation
- `context_management_conversation.json` - 20-turn demonstration output

## 8. API Testing Note

The 20-turn demonstration was run in offline mode. Live Gemini API execution was not verified because the available API quota was exhausted during the training session.

## Conclusion

The implementation demonstrates sliding-window context management, summarisation of older conversation history, preservation of important customer facts, and token budget validation.
