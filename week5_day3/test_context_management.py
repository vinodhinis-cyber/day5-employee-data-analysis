import pytest

from week5_day3.context_management import (
    SUMMARIZE_THRESHOLD,
    TOKEN_BUDGET,
    Conversation,
    check_budget,
    estimate_tokens,
)


def add_large_turn(conversation, turn, include_facts=False):
    if include_facts:
        question = "My name is Arun and my order ID is ORD-2045. "
    else:
        question = f"This is question number {turn}. "

    conversation.messages.extend(
        [
            {
                "role": "user",
                "content": question + ("Please help with my delivery. " * 150),
            },
            {
                "role": "assistant",
                "content": "I will help you with your request. " * 150,
            },
        ]
    )


def test_sliding_window_keeps_latest_five_turns():
    conversation = Conversation(window_size=5)

    for turn in range(1, 8):
        add_large_turn(conversation, turn, include_facts=(turn == 1))

    conversation.trim_history()

    assert len(conversation.messages) == 10
    assert "question number 3" in conversation.messages[0]["content"]
    assert "question number 7" in conversation.messages[-2]["content"]


def test_summarisation_preserves_important_facts():
    conversation = Conversation(window_size=2)

    for turn in range(1, 4):
        add_large_turn(conversation, turn, include_facts=(turn == 1))

    assert conversation.get_history_tokens() > SUMMARIZE_THRESHOLD

    conversation.trim_history()

    assert "Arun" in conversation.summary
    assert "ORD-2045" in conversation.summary


def test_summarisation_reduces_history():
    conversation = Conversation(window_size=2)

    for turn in range(1, 4):
        add_large_turn(conversation, turn, include_facts=(turn == 1))

    before = conversation.get_history_tokens()

    conversation.trim_history()

    after = conversation.get_history_tokens()

    assert after < before
    assert len(conversation.messages) == 4


def test_token_budget_accepts_valid_values():
    check_budget(
        system=100,
        history=500,
        context=200,
        output=500,
    )


def test_token_budget_rejects_excessive_history():
    with pytest.raises(ValueError, match="history budget exceeded"):
        check_budget(
            system=100,
            history=TOKEN_BUDGET["history"] + 1,
            context=100,
            output=500,
        )


def test_estimate_tokens_returns_positive_count():
    assert estimate_tokens("Hello world") > 0


def test_empty_text_has_zero_tokens():
    assert estimate_tokens("") == 0
