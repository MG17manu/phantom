import time
import wave

import numpy as np
import sounddevice as sd

SAMPLE_RATE = 16000
BLOCK_SECONDS = 0.1
SILENCE_LEVEL = 300
SILENCE_SECONDS = 1.5
WAIT_FOR_SPEECH_SECONDS = 10
MAX_SECONDS = 63


def record_until_silence():
    time.sleep(1.0)
    block_size = int(SAMPLE_RATE * BLOCK_SECONDS)
    chunks = []
    started = False
    quiet_time = 0.0
    total_time = 0.0

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16") as stream:
        while total_time < MAX_SECONDS:
            block, _ = stream.read(block_size)
            total_time += BLOCK_SECONDS
            loudness = np.abs(block).mean()

            if loudness > SILENCE_LEVEL:
                started = True
                quiet_time = 0.0
            elif started:
                quiet_time += BLOCK_SECONDS

            if started:
                chunks.append(block)
                if quiet_time >= SILENCE_SECONDS:
                    break
            elif total_time >= WAIT_FOR_SPEECH_SECONDS:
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