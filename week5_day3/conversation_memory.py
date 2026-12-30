import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = "gemini-3.8-flash"
API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None

SYSTEM_PROMPT = (
    "You are a helpful assistant. Remember and use the information "
    "provided earlier in this conversation."
)


def ask_without_history(message):
    """Send an independent request without previous conversation history."""
    if client is None:
        raise RuntimeError("GEMINI_API_KEY is missing from .env")

    response = client.models.generate_content(
        model=MODEL,
        contents=message,
    )
    return response.text


class Conversation:
    """Stores conversation messages and sends the full history to Gemini."""

    def __init__(self, system_prompt=SYSTEM_PROMPT):
        self.messages = [{"role": "system", "content": system_prompt}]

    def get_gemini_history(self):
        """Convert stored roles into Gemini's expected message format."""
        history = []

        for message in self.messages:
            if message["role"] == "system":
                continue

            role = "model" if message["role"] == "assistant" else "user"

            history.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=message["content"])],
                )
            )

        return history

    def count_history_tokens(self):
        """Count tokens in the full conversation, including system prompt."""
        history = self.get_gemini_history()

        result = client.models.count_tokens(
            model=MODEL,
            contents=history,
            config=types.CountTokensConfig(
                system_instruction=self.messages[0]["content"]
            ),
        )

        return result.total_tokens

    def send(self, user_message):
        """Append the user message, send full history, and store the answer."""
        if client is None:
            raise RuntimeError("GEMINI_API_KEY is missing from .env")

        self.messages.append({"role": "user", "content": user_message})

        response = client.models.generate_content(
            model=MODEL,
            contents=self.get_gemini_history(),
            config=types.GenerateContentConfig(
                system_instruction=self.messages[0]["content"],
                temperature=0.2,
            ),
        )

        assistant_message = response.text or "No text response received."

        self.messages.append({"role": "assistant", "content": assistant_message})

        token_count = self.count_history_tokens()

        print(f"\nUSER: {user_message}")
        print(f"ASSISTANT: {assistant_message}")
        print(f"History tokens after this turn: {token_count}")

        return assistant_message

    def save(self, filename):
        """Save the complete conversation to a JSON file."""
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(self.messages, file, indent=4, ensure_ascii=False)

        print(f"\nConversation saved to: {filename}")

    @classmethod
    def load(cls, filename):
        """Load a saved conversation from a JSON file."""
        with open(filename, "r", encoding="utf-8") as file:
            messages = json.load(file)

        if (
            not isinstance(messages, list)
            or not messages
            or messages[0].get("role") != "system"
        ):
            raise ValueError("Invalid conversation JSON format")

        conversation = cls()
        conversation.messages = messages

        print(f"Conversation loaded from: {filename}")
        return conversation


def demonstrate_statelessness():
    """Make two separate calls without passing conversation history."""
    print("\n========== STATELESS LLM DEMONSTRATION ==========")

    first = ask_without_history("My name is Arun.")
    print("\nCALL 1 - USER: My name is Arun.")
    print(f"CALL 1 - ASSISTANT: {first}")

    second = ask_without_history("What is my name?")
    print("\nCALL 2 - USER: What is my name?")
    print(f"CALL 2 - ASSISTANT: {second}")

    print("\nBoth calls were independent. No message history was supplied.")


def main():
    if client is None:
        print("GEMINI_API_KEY is missing. Check your .env file.")
        return

    try:
        demonstrate_statelessness()

        print("\n========== CONVERSATION MEMORY DEMONSTRATION ==========")

        conversation = Conversation()

        six_turns = [
            "My name is Arun.",
            "I work as a Python developer.",
            "I am learning about large language models.",
            "What is my name?",
            "What programming language do I work with?",
            "What am I learning about?",
        ]

        for turn_number, message in enumerate(six_turns, start=1):
            print(f"\n========== TURN {turn_number} ==========")
            conversation.send(message)

        filename = Path(__file__).with_name("conversation_memory.json")

        conversation.save(filename)

        print("\n========== LOAD SAVED CONVERSATION ==========")
        loaded_conversation = Conversation.load(filename)

        print(f"Total stored messages: {len(loaded_conversation.messages)}")
        print("Stored roles:")
        for message in loaded_conversation.messages:
            print(f"- {message['role']}")

    except Exception as error:
        print(f"\nGemini API error: {error}")
        print("Live demonstration could not finish. Check API availability.")


if __name__ == "__main__":
    main()
