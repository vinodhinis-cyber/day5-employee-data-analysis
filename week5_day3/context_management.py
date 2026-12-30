"""Week 5 Day 3 - Task 1: Context Management."""

import argparse
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None


MODEL = "gemini-3.8-flash"

SYSTEM_PROMPT = (
    "You are a helpful customer support assistant. "
    "Remember important customer details, names, and order IDs."
)

TOKEN_BUDGET = {
    "system": 500,
    "history": 3000,
    "context": 2000,
    "output": 1000,
}

SUMMARIZE_THRESHOLD = 2000
WINDOW_TURNS = 5

OUTPUT_FILE = Path(__file__).with_name("context_management_conversation.json")


def estimate_tokens(text):
    """Estimate tokens locally."""
    if not text.strip():
        return 0
    return max(1, int(len(text.split()) * 1.3))


def messages_to_text(messages):
    """Convert messages to text."""
    return "\n".join(f"{message['role']}: {message['content']}" for message in messages)


def check_budget(system, history, context, output):
    """Check token budgets before an API call."""
    values = {
        "system": system,
        "history": history,
        "context": context,
        "output": output,
    }

    total = sum(values.values())
    total_limit = sum(TOKEN_BUDGET.values())

    for category, tokens in values.items():
        if tokens > TOKEN_BUDGET[category]:
            raise ValueError(
                f"{category} budget exceeded: " f"{tokens}/{TOKEN_BUDGET[category]}"
            )

    if total > total_limit:
        raise ValueError(f"Total token budget exceeded: {total}/{total_limit}")

    print(
        f"Budget check: {total}/{total_limit} tokens "
        f"(system={system}, history={history}, "
        f"context={context}, output={output})"
    )


def extract_important_facts(text):
    """Extract names and order IDs."""
    facts = []

    names = re.findall(
        r"\b(?:My name is|I am|I'm|Customer name:)\s+"
        r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
        text,
    )
    order_ids = re.findall(r"\bORD-\d+\b", text)

    for name in names:
        fact = f"Customer name: {name}"
        if fact not in facts:
            facts.append(fact)

    for order_id in order_ids:
        fact = f"Order ID: {order_id}"
        if fact not in facts:
            facts.append(fact)

    return facts


def offline_summarizer(old_messages, previous_summary=""):
    """Create a compact summary and preserve important customer facts."""
    old_text = messages_to_text(old_messages)

    # Extract facts from both the older messages and previous summary.
    combined_text = f"{previous_summary}\n{old_text}"
    facts = extract_important_facts(combined_text)

    if not facts:
        facts.append("Earlier conversation contained customer support questions.")

    return "Important conversation facts:\n" + "\n".join(f"- {fact}" for fact in facts)


class Conversation:
    """Manage conversation history, summaries, and token budgets."""

    def __init__(self, live=False, window_size=WINDOW_TURNS):
        self.system_prompt = SYSTEM_PROMPT
        self.window_size = window_size
        self.messages = []
        self.summary = ""
        self.live = live
        self.client = None

        if self.live:
            load_dotenv()
            api_key = os.getenv("GEMINI_API_KEY")

            if not api_key:
                raise ValueError("GEMINI_API_KEY was not found.")

            if genai is None:
                raise ImportError("Install google-genai first.")

            self.client = genai.Client(api_key=api_key)

    def get_history_tokens(self):
        return estimate_tokens(messages_to_text(self.messages))

    def get_context_tokens(self):
        return estimate_tokens(self.summary)

    def summarise_old_history(self, old_messages):
        """Summarise older messages."""
        if not old_messages:
            return self.summary

        if not self.live:
            return offline_summarizer(old_messages, self.summary)

        old_text = messages_to_text(old_messages)

        check_budget(
            estimate_tokens(self.system_prompt),
            estimate_tokens(old_text),
            self.get_context_tokens(),
            TOKEN_BUDGET["output"],
        )

        prompt = (
            "Summarise the older conversation briefly. "
            "Preserve names, order IDs, and important facts.\n\n"
            f"Previous summary:\n{self.summary}\n\n"
            f"Older messages:\n{old_text}"
        )

        response = self.client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                max_output_tokens=TOKEN_BUDGET["output"],
            ),
        )

        return response.text or offline_summarizer(old_messages, self.summary)

    def trim_history(self):
        """Summarise old turns and keep only the latest complete turns."""
        before = self.get_history_tokens() + self.get_context_tokens()

        keep_count = self.window_size * 2

        if self.get_history_tokens() > SUMMARIZE_THRESHOLD:
            old_messages = self.messages[:-keep_count]
            recent_messages = self.messages[-keep_count:]

            if old_messages:
                self.summary = self.summarise_old_history(old_messages)
                self.messages = recent_messages
                print("Summarisation triggered.")

        if len(self.messages) > keep_count:
            self.messages = self.messages[-keep_count:]

        after = self.get_history_tokens() + self.get_context_tokens()

        if before != after:
            print(f"Tokens before trimming: {before}")
            print(f"Tokens after trimming:  {after}")

        print(f"Sliding window: kept {len(self.messages) // 2} turns.")

    def call_gemini(self, user_prompt):
        """Check token budgets before calling Gemini."""
        history_text = messages_to_text(self.messages)
        history_tokens = estimate_tokens(history_text)
        context_tokens = self.get_context_tokens()

        check_budget(
            estimate_tokens(self.system_prompt),
            history_tokens,
            context_tokens,
            TOKEN_BUDGET["output"],
        )

        full_prompt = (
            f"Conversation summary:\n{self.summary}\n\n"
            f"Recent conversation:\n{history_text}\n\n"
            f"User: {user_prompt}"
        )

        response = self.client.models.generate_content(
            model=MODEL,
            contents=full_prompt,
            config=types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                max_output_tokens=TOKEN_BUDGET["output"],
            ),
        )

        return response.text or "No response generated."

    def send(self, user_prompt):
        """Add a user message and generate a response."""
        self.messages.append({"role": "user", "content": user_prompt})
        self.trim_history()

        if self.live:
            try:
                answer = self.call_gemini(user_prompt)
            except Exception as error:
                answer = f"Gemini API unavailable: {error}"
        else:
            answer = "Offline demo response: I have received your message."

        self.messages.append({"role": "assistant", "content": answer})
        self.trim_history()

        return answer

    def save(self):
        """Save the conversation to JSON."""
        data = {
            "system_prompt": self.system_prompt,
            "summary": self.summary,
            "messages": self.messages,
        }

        OUTPUT_FILE.write_text(
            json.dumps(data, indent=4, ensure_ascii=False),
            encoding="utf-8",
        )

        print(f"\nConversation saved to: {OUTPUT_FILE}")


def run_20_turn_demo(live=False):
    """Run a 20-turn conversation."""
    conversation = Conversation(live=live)

    print("\n========== CONTEXT MANAGEMENT DEMO ==========")
    print(f"Mode: {'LIVE GEMINI' if live else 'OFFLINE'}")
    print(f"Summarisation threshold: {SUMMARIZE_THRESHOLD} tokens")
    print(f"Sliding window: last {WINDOW_TURNS} turns")

    for turn in range(1, 21):
        if turn == 1:
            prompt = (
                "My name is Arun and my order ID is ORD-2045. "
                "Please remember these details. "
            ) + ("I need help checking my order status. " * 45)
        elif turn == 19:
            prompt = "What is my order ID?"
        elif turn == 20:
            prompt = "What is my name?"
        else:
            prompt = (
                f"This is conversation turn {turn}. "
                "I need help with delivery and customer support. "
            ) * 20

        print(f"\n--- Turn {turn} ---")
        print(f"USER: {prompt[:120]}...")
        answer = conversation.send(prompt)
        print(f"ASSISTANT: {answer[:150]}")

    print("\n========== FINAL RESULTS ==========")
    print(f"Summary:\n{conversation.summary}")
    print(f"Recent messages: {len(conversation.messages)}")
    print(f"History tokens: {conversation.get_history_tokens()}")
    print(f"Summary tokens: {conversation.get_context_tokens()}")

    combined_summary = conversation.summary.lower()
    print(f"Arun preserved in summary: {'arun' in combined_summary}")
    print(f"ORD-2045 preserved in summary: {'ord-2045' in combined_summary}")

    conversation.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()

    run_20_turn_demo(live=args.live)
