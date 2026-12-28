import os

from anthropic import Anthropic
from dotenv import load_dotenv
from openai import OpenAI

# Load API keys
load_dotenv()

openai_key = os.getenv("OPENAI_API_KEY")
anthropic_key = os.getenv("ANTHROPIC_API_KEY")

# Initialize clients only when keys are available
openai_client = OpenAI(api_key=openai_key) if openai_key else None
claude_client = Anthropic(api_key=anthropic_key) if anthropic_key else None


# OpenAI API call
def ask_openai(prompt):
    if openai_client is None:
        raise ValueError("OpenAI API key is missing")

    response = openai_client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=300,
    )

    return {
        "model": response.model,
        "answer": response.choices[0].message.content,
        "input_tokens": response.usage.prompt_tokens,
        "output_tokens": response.usage.completion_tokens,
    }


# Anthropic API call
def ask_claude(prompt, system):
    if claude_client is None:
        raise ValueError("Anthropic API key is missing")

    response = claude_client.messages.create(
        model="claude-3-5-haiku-latest",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
        system=system,
    )

    return {
        "model": response.model,
        "answer": response.content[0].text,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
    }


# Three common questions
questions = [
    "What is Python? Explain briefly.",
    "What is the difference between AI and Machine Learning?",
    "Explain what an API is with a simple example.",
]

system_instruction = (
    "You are a helpful technical tutor. " "Give simple and clear answers."
)


# Ask both models the same questions
for i, question in enumerate(questions, start=1):

    print("\n" + "=" * 60)
    print(f"QUESTION {i}: {question}")
    print("=" * 60)

    # OpenAI response
    print("\n--- OPENAI ---")

    try:
        result = ask_openai(question)

        print("Model:", result["model"])
        print("Answer:", result["answer"])
        print("Input Tokens:", result["input_tokens"])
        print("Output Tokens:", result["output_tokens"])

    except Exception as error:
        print("OpenAI request failed:", error)

    # Anthropic response
    print("\n--- ANTHROPIC ---")

    try:
        result = ask_claude(question, system_instruction)

        print("Model:", result["model"])
        print("Answer:", result["answer"])
        print("Input Tokens:", result["input_tokens"])
        print("Output Tokens:", result["output_tokens"])

    except Exception as error:
        print("Anthropic request failed:", error)
