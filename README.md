# Phantom

A voice AI assistant with an animated web interface. Say "Phantom" and a masked hero character flies in over a night city, listens, thinks and answers out loud. Say "goodbye" and he flies away and the moon turns red.

Built from scratch in Python, using free API tiers only.

## Features

- Hands-free voice loop: listen, transcribe, think, speak
- Wake word ("Phantom") with fuzzy matching for misheard variants
- Voice commands: goodbye, sleep, shut down
- Tools the model can call: current time, save and read notes, open approved websites, Google search
- Persistent conversation memory across restarts
- Noise handling: voice activity detection, speaker-loudness tracking, Whisper confidence filtering
- Echo protection so the assistant does not answer its own voice
- Backup voice (Windows speech) when the free cloud voice quota runs out
- Live animated web UI: flight in and out, landing pose, glowing eyes while talking, sleeping pose, night scene with moon, city lights, river and fireflies

## How it works

```
microphone -> ears.py (VAD) -> stt.py (Whisper) -> wakeword.py / commands.py
          -> assistant.py (LLM + tools) -> tts.py (speech) -> speakers
                     |
                     +-> bus.py -> server.py (Flask, server-sent events) -> static/index.html
```

| File | Purpose |
| --- | --- |
| `src/phantom/assistant.py` | Main loop: ties every part together |
| `src/phantom/brain.py` | LLM client and model settings |
| `src/phantom/ears.py` | Records speech and stops when you stop talking |
| `src/phantom/stt.py` | Speech to text, with junk and confidence filtering |
| `src/phantom/tts.py` | Text to speech, with a backup voice |
| `src/phantom/tools.py` | Time and notes tools |
| `src/phantom/web_tools.py` | Open approved websites, web search |
| `src/phantom/wakeword.py` | Wake word and awake window |
| `src/phantom/commands.py` | Goodbye, sleep and shutdown commands |
| `src/phantom/echo.py` | Removes the assistant's own voice from what it hears |
| `src/phantom/memory.py` | Saves and loads the conversation |
| `src/phantom/bus.py` | Event bus between the assistant and the UI |
| `src/phantom/server.py` | Flask server that streams events to the browser |
| `src/phantom/static/index.html` | The animated interface |

## Tech

- Python 3.12, managed with `uv`
- Groq API (free tier): chat model `openai/gpt-oss-20b`, speech to text `whisper-large-v3`, text to speech `canopylabs/orpheus-v1-english`
- `sounddevice`, `numpy`, `webrtcvad-wheels` for audio
- Flask for the live UI stream
- Plain HTML, CSS, JavaScript and canvas for the interface

## Setup

Developed on Windows with WSL2 (Ubuntu). Audio comes through WSLg.

1. Install system audio libraries:

   ```bash
   sudo apt update
   sudo apt install -y libportaudio2 pulseaudio-utils
   ```

2. Install dependencies:

   ```bash
   uv sync
   ```

3. Get a free API key at <https://console.groq.com/keys> and create a `.env` file in the project root:

   ```
   GROQ_API_KEY=your_key_here
   ```

   Never commit this file. It is already in `.gitignore`.

4. Accept the terms for the text-to-speech model once at <https://console.groq.com/playground?model=canopylabs%2Forpheus-v1-english>.

5. Run:

   ```bash
   uv run python src/phantom/assistant.py
   ```

   The interface opens at <http://localhost:8765>.

## Usage

| Say | What happens |
| --- | --- |
| "Phantom, what is the time?" | He flies in and answers |
| "Phantom, save a note: buy milk" | Saves the note |
| "Phantom, search the web for ..." | Opens a Google search |
| "Phantom, open YouTube" | Opens an approved site |
| "Sleep" | He goes to sleep until you say "Phantom" |
| "Goodbye" | He flies away; say "Phantom" to call him back |
| "Phantom, shut down" | Stops the program |

## Notes

- Headphones give the best results, because the microphone then cannot hear the speakers.
- Free-tier limits apply. When the cloud voice quota is used up, Phantom switches to the built-in Windows voice.
- Personal files (`.env`, `notes.txt`, `history.json`) are ignored by Git.
