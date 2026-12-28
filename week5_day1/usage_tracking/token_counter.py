import json
from pathlib import Path

import tiktoken

CONFIG_PATH = Path(__file__).parent / "config.json"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def count_tokens(messages, model):
    config = load_config()

    if model not in config["models"]:
        raise ValueError(f"Model not found in config: {model}")

    model_config = config["models"][model]
    encoding = tiktoken.get_encoding(model_config["encoding"])

    total_tokens = 0

    for message in messages:
        role = message.get("role", "")
        content = message.get("content", "")

        total_tokens += len(encoding.encode(role))
        total_tokens += len(encoding.encode(content))
        total_tokens += 4  # Approximate message formatting overhead

    total_tokens += 2  # Approximate conversation ending overhead

    context_limit = model_config["context_limit"]

    if total_tokens > context_limit:
        raise ValueError(
            f"Context limit exceeded: {total_tokens} tokens "
            f"(limit: {context_limit})"
        )

    return total_tokens
