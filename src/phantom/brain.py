import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

MODEL = "openai/gpt-oss-20b"

SYSTEM_PROMPT = (
    "You are Phantom, a smart, calm and witty personal AI assistant. "
    "Keep answers short and clear. Address the user politely."
)


def main():
    history = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("Phantom online. Type 'exit' to quit.")

    while True:
        user_text = input("You: ").strip()
        if user_text.lower() in ("exit", "quit"):
            print("Phantom: Goodbye.")
            break
        if not user_text:
            continue

        history.append({"role": "user", "content": user_text})
        response = client.chat.completions.create(model=MODEL, messages=history)
        reply = response.choices[0].message.content
        history.append({"role": "assistant", "content": reply})
        print(f"Phantom: {reply}")


if __name__ == "__main__":
    main()