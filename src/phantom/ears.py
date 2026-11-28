import collections
import time
import wave

import numpy as np
import sounddevice as sd
import webrtcvad

SAMPLE_RATE = 16000
FRAME_MS = 30
FRAME_SIZE = int(SAMPLE_RATE * FRAME_MS / 1000)
VAD_MODE = 3
START_WINDOW = 10
START_RATIO = 0.7
MIN_ENERGY = 200
SILENCE_SECONDS = 1.0
WAIT_FOR_SPEECH_SECONDS = 10
MAX_SECONDS = 30


def record_until_silence():
    time.sleep(1.0)
    print("Speak now...")
    vad = webrtcvad.Vad(VAD_MODE)
    recent = collections.deque(maxlen=START_WINDOW)
    pre_roll = collections.deque(maxlen=20)
    chunks = []
    started = False
    silent_frames = 0
    silence_limit = int(SILENCE_SECONDS * 1000 / FRAME_MS)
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
                recent.append((block, is_speech))
                speech_count = sum(1 for _, speech in recent if speech)
                if len(recent) == START_WINDOW and speech_count >= START_RATIO * START_WINDOW:
                    started = True
                    chunks.extend(pre_roll)
                elif total_time >= WAIT_FOR_SPEECH_SECONDS:
                    return None
                continue

            chunks.append(block)
            if is_speech:
                silent_frames = 0
            else:
                silent_frames += 1
                if silent_frames >= silence_limit:
                    break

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
    print("Listening... speak now.")
    audio = record_until_silence()
    if audio is None:
        print("I heard nothing.")
    else:
        save_wav(audio, "/tmp/phantom_test.wav")
        print(f"Recorded {len(audio) / SAMPLE_RATE:.1f} seconds.")