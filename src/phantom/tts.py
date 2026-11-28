import os
import re
import subprocess

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

TTS_MODEL = "canopylabs/orpheus-v1-english"
VOICE = "troy"
MAX_CHARS = 190
AUDIO_PATH = "/tmp/phantom_output.wav"


def split_text(text):
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks = []
    current = ""
    for sentence in sentences:
        while len(sentence) > MAX_CHARS:
            cut = sentence.rfind(" ", 0, MAX_CHARS)
            if cut == -1:
                cut = MAX_CHARS
            if current:
                chunks.append(current)
                current = ""
            chunks.append(sentence[:cut])
            sentence = sentence[cut:].strip()
        if len(current) + len(sentence) + 1 <= MAX_CHARS:
            current = f"{current} {sentence}".strip()
        else:
            if current:
                chunks.append(current)
            current = sentence
    if current:
        chunks.append(current)
    return chunks


def speak(text):
    for chunk in split_text(text):
        response = client.audio.speech.create(
            model=TTS_MODEL,
            voice=VOICE,
            input=chunk,
            response_format="wav",
        )
        with open(AUDIO_PATH, "wb") as f:
            f.write(response.content)
        subprocess.run(["paplay", AUDIO_PATH], check=True)


if __name__ == "__main__":
    speak("Hello. Phantom is online and ready to help you.")