import json
import random
import time

from phantom.brain import client, MODEL
from phantom.memory import load_history, save_history
from phantom.echo import is_echo
from phantom.commands import parse_command
from phantom.wakeword import check_wake, go_to_sleep, is_awake
from phantom.ears import record_until_silence
from phantom.stt import transcribe
from phantom.tools import TOOL_FUNCTIONS, TOOL_SCHEMAS
from phantom.tts import speak
from phantom.web_tools import WEB_TOOL_FUNCTIONS, WEB_TOOL_SCHEMAS

ALL_FUNCTIONS = {**TOOL_FUNCTIONS, **WEB_TOOL_FUNCTIONS}
ALL_SCHEMAS = TOOL_SCHEMAS + WEB_TOOL_SCHEMAS

SYSTEM_PROMPT = (
    "You are Phantom, a smart, calm and witty voice assistant. "
    "Your replies are spoken aloud, so answer in one to three short, plain "
    "sentences. Never use markdown, lists, symbols or emojis. "
    "You have no clock of your own, so always use the time tool "
    "for questions about the time, date or day. "
    "When the user asks to open a website or search the web, you must "
    "call the matching tool instead of answering from your own knowledge. "
    "If a request has several parts, call a tool for each part."
)

EXIT_WORDS = ("goodbye", "good bye", "exit", "quit")
MAX_TOOL_ROUNDS = 5
GREETINGS = ("Yes, boss.", "Hey boss.", "At your service, boss.")


def run_tool(call):
    print("[tool]", call.function.name, call.function.arguments)
    function = ALL_FUNCTIONS.get(call.function.name)
    if function is None:
        return f"Unknown tool: {call.function.name}"
    try:
        arguments = json.loads(call.function.arguments or "{}")
        return str(function(**arguments))
    except Exception as error:
        return f"Tool error: {error}"


def ask(history, user_text):
    history.append({"role": "user", "content": user_text})

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.completions.create(
            model=MODEL,
            messages=history,
            tools=ALL_SCHEMAS,
        )
        message = response.choices[0].message

        if not message.tool_calls:
            reply = (message.content or "").strip()
            history.append({"role": "assistant", "content": reply})
            save_history(history)
            return reply

        history.append(
            {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments,
                        },
                    }
                    for call in message.tool_calls
                ],
            }
        )
        for call in message.tool_calls:
            history.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": run_tool(call),
                }
            )

    return "Sorry, I could not finish that request."


def main():
    history = [{"role": "system", "content": SYSTEM_PROMPT}] + load_history()
    speak("Phantom online.")

    while True:
        print("Listening...")
        audio = record_until_silence()
        if audio is None:
            continue

        t0 = time.time()
        user_text = transcribe(audio)
        print(f"[time] speech-to-text {time.time() - t0:.1f}s")
        if not user_text:
            continue
        if is_echo(user_text):
            print("(ignored, own voice):", user_text)
            continue
        command = parse_command(user_text)
        if command == "exit":
            print("You:", user_text)
            speak("Goodbye, boss.")
            break
        if command == "sleep":
            print("You:", user_text)
            go_to_sleep()
            speak("Going to sleep, boss. Say Phantom to wake me.")
            continue
        was_awake = is_awake()
        heard = check_wake(user_text)
        if heard is None:
            print("(ignored, no wake word):", user_text)
            continue
        greeting = None if was_awake else random.choice(GREETINGS)
        if heard == "":
            speak(greeting or "Yes, boss?")
            continue
        user_text = heard
        print("You:", user_text)


        try:
            t1 = time.time()
            reply = ask(history, user_text)
            print(f"[time] thinking {time.time() - t1:.1f}s")
        except Exception as error:
            print("Error:", error)
            speak("Sorry, I had a problem. Please try again.")
            continue

        print("Phantom:", reply)
        t2 = time.time()
        speak(f"{greeting} {reply}" if greeting else reply)
        print(f"[time] speaking {time.time() - t2:.1f}s")


if __name__ == "__main__":
    main()