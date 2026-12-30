import json

from week5_day3.conversation_memory import Conversation


def test_conversation_starts_with_system_message():
    conversation = Conversation()

    assert conversation.messages[0]["role"] == "system"
    assert conversation.messages[0]["content"]


def test_conversation_stores_user_and_assistant_messages():
    conversation = Conversation()

    conversation.messages.append({"role": "user", "content": "My name is Arun."})
    conversation.messages.append({"role": "assistant", "content": "Hello Arun!"})

    assert conversation.messages[1]["role"] == "user"
    assert conversation.messages[2]["role"] == "assistant"


def test_gemini_history_excludes_system_message():
    conversation = Conversation()

    conversation.messages.extend(
        [
            {"role": "user", "content": "My name is Arun."},
            {"role": "assistant", "content": "Hello Arun!"},
        ]
    )

    history = conversation.get_gemini_history()

    assert len(history) == 2
    assert history[0].role == "user"
    assert history[1].role == "model"


def test_save_and_load_conversation(tmp_path):
    conversation = Conversation()

    conversation.messages.extend(
        [
            {"role": "user", "content": "My name is Arun."},
            {"role": "assistant", "content": "Hello Arun!"},
        ]
    )

    filename = tmp_path / "conversation.json"
    conversation.save(filename)

    loaded = Conversation.load(filename)

    assert loaded.messages == conversation.messages


def test_saved_json_has_correct_role_format(tmp_path):
    conversation = Conversation()

    conversation.messages.extend(
        [
            {"role": "user", "content": "My name is Arun."},
            {"role": "assistant", "content": "Hello Arun!"},
        ]
    )

    filename = tmp_path / "conversation.json"
    conversation.save(filename)

    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert [message["role"] for message in data] == [
        "system",
        "user",
        "assistant",
    ]
