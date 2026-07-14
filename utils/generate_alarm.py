"""
Generates a simple two-tone alarm beep as static/sounds/alarm.wav so the
alarm system works out of the box with no external audio assets.
Run once: python utils/generate_alarm.py
"""
import math
import os
import struct
import wave

OUTPUT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "static", "sounds", "alarm.wav",
)


def generate_alarm(path=OUTPUT_PATH, duration=1.2, sample_rate=44100):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n_samples = int(duration * sample_rate)
    freq_a, freq_b = 880.0, 660.0
    switch_every = int(0.15 * sample_rate)

    frames = bytearray()
    for i in range(n_samples):
        freq = freq_a if (i // switch_every) % 2 == 0 else freq_b
        value = int(32767 * 0.5 * math.sin(2 * math.pi * freq * (i / sample_rate)))
        frames += struct.pack("<h", value)

    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))

    print(f"Alarm sound written to {path}")


if __name__ == "__main__":
    generate_alarm()
