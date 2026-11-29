import json
import random
import time

from phantom import bus
from phantom.brain import MODEL, client
from phantom.commands import parse_command
from phantom.ears import record_until_silence
from phantom.echo import is_echo
from phantom.memory import load_history, save_history
from phantom.server import PORT, start_server
from phantom.stt import quality as stt_quality
from phantom.stt import transcribe
from phantom.tools import TOOL_FUNCTIONS, TOOL_SCHEMAS
from phantom.tts import speak
from phantom.wakeword import check_wake, go_to_sleep, has_wake_word, is_awake
from phantom.web_tools import WEB_TOOL_FUNCTIONS, WEB_TOOL_SCHEMAS, _open_url

ALL_FUNCTIONS = {**TOOL_FUNCTIONS, **WEB_TOOL_FUNCTIONS}
ALL_SCHEMAS = TOOL_SCHEMAS + WEB_TOOL_SCHEMAS

SYSTEM_PROMPT = (
    "You are Phantom, a smart, calm and witty voice assistant. "
    "Your replies are spoken aloud, so answer in one to three short, plain "
    "sentences. Never use markdown, lists, symbols or emojis. "
    "You have no clock of your own, so always use the time tool "
    "for questions about the time, date or day, and never state them from memory. "
    "When the user asks to open a website or search the web, you must "
    "call the matching tool instead of answering from your own knowledge. "
    "If a request has several parts, call a tool for each part."
)

MAX_TOOL_ROUNDS = 5
GREETINGS = ("Yes, boss.", "Hey boss.", "At your service, boss.")
ARRIVE_SECONDS = 6.3


def run_tool(call):
    print("[tool]", call.function.name, call.function.arguments)
    bus.tool(call.function.name, call.function.arguments or "")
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


def say_aloud(text):
    bus.chat("phantom", text)
    bus.state("speaking")
    speak(text)
    bus.state("idle")


def arrive():
    first = bus.presence == "away"
    bus.state("idle")
    bus.presence = "up"
    time.sleep(ARRIVE_SECONDS if first else 0.8)


def main():
    history = [{"role": "system", "content": SYSTEM_PROMPT}] + load_history()
    start_server()
    time.sleep(1)
    _open_url(f"http://localhost:{PORT}")
    print(f"Phantom UI: http://localhost:{PORT}")
    print("Say 'Phantom' to wake me.")

    while True:
        print("Listening...")
        audio = record_until_silence()
        if bus.presence == "up" and is_awake():
            bus.state("idle")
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
        if command == "shutdown" and not (is_awake() or has_wake_word(user_text)):
            command = None
        if command == "exit":
            print("You:", user_text)
            if bus.presence in ("up", "sleep"):
                bus.emit({"type": "leave"})
                bus.chat("phantom", "Goodbye, boss.")
                speak("Goodbye, boss.")
                bus.presence = "away"
                bus.last_state = {"type": "state", "state": "away"}
                go_to_sleep()
                time.sleep(6)
            continue
        if command == "shutdown":
            print("You:", user_text)
            if bus.presence in ("up", "sleep"):
                bus.emit({"type": "leave"})
                bus.chat("phantom", "Shutting down. Goodbye, boss.")
                speak("Shutting down. Goodbye, boss.")
                time.sleep(6)
            else:
                speak("Shutting down, boss.")
            break
        if command == "sleep":
            print("You:", user_text)
            if bus.presence == "up":
                go_to_sleep()
                bus.chat("you", user_text)
                say_aloud("Going to sleep, boss. Say Phantom to wake me.")
                bus.state("sleep")
                bus.presence = "sleep"
            continue

        was_awake = is_awake()
        wake_here = has_wake_word(user_text)
        heard = check_wake(user_text)
        if heard is not None and not wake_here:
            if (stt_quality["logprob"] < -0.7 or stt_quality["no_speech"] > 0.3
                    or len(heard.split()) < 2):
                print("(ignored, unsure follow-up):", user_text, stt_quality)
                continue
        if heard is None:
            print("(ignored, no wake word):", user_text)
            continue

        greeting = None if was_awake else random.choice(GREETINGS)
        if bus.presence != "up":
            arrive()
        if heard == "":
            say_aloud(greeting or "Yes, boss?")
            continue

        user_text = heard
        print("You:", user_text)
        bus.chat("you", user_text)
        bus.state("thinking")

        try:
            t1 = time.time()
            reply = ask(history, user_text)
            print(f"[time] thinking {time.time() - t1:.1f}s")
        except Exception as error:
            print("Error:", error)
            say_aloud("Sorry, I had a problem. Please try again.")
            continue

        print("Phantom:", reply)
        say_aloud(f"{greeting} {reply}" if greeting else reply)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye.")
