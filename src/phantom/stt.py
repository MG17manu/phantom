import os

from dotenv import load_dotenv
from openai import OpenAI

from phantom.ears import record_until_silence, save_wav

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

STT_MODEL = "whisper-large-v3"
quality = {"logprob": 0.0, "no_speech": 0.0}
AUDIO_PATH = "/tmp/phantom_input.wav"


def transcribe(audio):
    save_wav(audio, AUDIO_PATH)
    with open(AUDIO_PATH, "rb") as f:
        result = client.audio.transcriptions.create(
            model=STT_MODEL,
            file=f,
            language="en",
            prompt="Phantom. Hey Phantom, what is the time? Phantom, goodbye. Manohara Gowda H N from Mysuru, Karnataka.",
            temperature=0,
            response_format="verbose_json",
        )
    segments = getattr(result, "segments", None) or []
    kept = []
    quality["logprob"] = 0.0
    quality["no_speech"] = 0.0
    for seg in segments:
        get = seg.get if isinstance(seg, dict) else (lambda k, d=None, s=seg: getattr(s, k, d))
        print(f"[stt] no_speech={get('no_speech_prob', 0):.2f} logprob={get('avg_logprob', 0):.2f}")
        quality["logprob"] = min(quality["logprob"], get("avg_logprob", 0))
        quality["no_speech"] = max(quality["no_speech"], get("no_speech_prob", 0))
        if get("no_speech_prob", 0) > 0.5 or get("avg_logprob", 0) < -1.0:
            print("[stt] dropped:", get("text", ""))
            continue
        kept.append(get("text", ""))
    text = (" ".join(kept) if segments else result.text).strip()
    letters = [c for c in text if c.isalpha()]
    junk = ("thanks for watching", "thank you for watching", "subtitles by")
    if len(letters) < 3 or any(j in text.lower() for j in junk):
        return ""
    return text


if __name__ == "__main__":
    print("Listening... speak now.")
    audio = record_until_silence()
    if audio is None:
        print("I heard nothing.")
    else:
        print("You said:", transcribe(audio))