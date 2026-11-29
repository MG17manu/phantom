import collections
import time
import wave

import numpy as np
import sounddevice as sd
import webrtcvad

from phantom import bus
from phantom.wakeword import is_awake

SAMPLE_RATE = 16000
FRAME_MS = 30
FRAME_SIZE = int(SAMPLE_RATE * FRAME_MS / 1000)
VAD_MODE = 3
START_WINDOW = 10
START_RATIO = 0.7
MIN_ENERGY = 200
RELATIVE_FRACTION = 0.5
SILENCE_SECONDS = 0.7
WAIT_FOR_SPEECH_SECONDS = 10
MAX_SECONDS = 20


def _live():
    return bus.presence == "up" and is_awake()


def record_until_silence():
    time.sleep(2.0)
    print("Speak now...")
    vad = webrtcvad.Vad(VAD_MODE)
    recent = collections.deque(maxlen=START_WINDOW)
    pre_roll = collections.deque(maxlen=20)
    chunks = []
    started = False
    silent_frames = 0
    frames = 0
    silence_limit = int(SILENCE_SECONDS * 1000 / FRAME_MS)
    speech_level = 0.0
    total_time = 0.0

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        blocksize=FRAME_SIZE,
    ) as stream:
        while total_time < MAX_SECONDS:
            block, _ = stream.read(FRAME_SIZE)
            total_time += FRAME_MS / 1000
            energy = float(np.abs(block).mean())
            is_speech = energy > MIN_ENERGY and vad.is_speech(
                block.tobytes(), SAMPLE_RATE
            )

            if not started:
                pre_roll.append(block)
                recent.append((is_speech, energy))
                speech_count = sum(1 for speech, _ in recent if speech)
                if len(recent) == START_WINDOW and speech_count >= START_RATIO * START_WINDOW:
                    started = True
                    chunks.extend(pre_roll)
                    levels = [e for speech, e in recent if speech]
                    speech_level = float(np.mean(levels))
                    print(f"[mic] your level={speech_level:.0f}")
                    if _live():
                        bus.state("hearing")
                elif total_time >= WAIT_FOR_SPEECH_SECONDS:
                    return None
                continue

            chunks.append(block)
            frames += 1
            if frames % 4 == 0 and _live():
                bus.level(min(1.0, energy / 4000))
            loud_enough = energy >= RELATIVE_FRACTION * speech_level
            if is_speech and loud_enough:
                silent_frames = 0
                speech_level = 0.95 * speech_level + 0.05 * energy
            else:
                silent_frames += 1
                if silent_frames >= silence_limit:
                    break

    if _live():
        bus.level(0)
    if not chunks:
        return None
    return np.concatenate(chunks)


def save_wav(audio, path):
    with wave.open(path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SAMPLE_RATE)
        f.writeframes(audio.tobytes())


if __name__ == "__main__":
    print("Listening...")
    audio = record_until_silence()
    if audio is None:
        print("I heard nothing.")
    else:
        save_wav(audio, "/tmp/phantom_test.wav")
        print(f"Recorded {len(audio) / SAMPLE_RATE:.1f} seconds.")
