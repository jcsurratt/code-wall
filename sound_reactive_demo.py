"""
sound_reactive_demo.py

A beginner-friendly sound reactive demo.

Mode 1 (recommended): microphone mode
- Uses your computer microphone loudness
- Maps loudness to panel brightness and hue

Mode 2: simulator mode
- No extra packages needed
- Uses random values so students can still see logic flow

Install optional packages for microphone mode:
    pip install sounddevice numpy

Run:
    python sound_reactive_demo.py
"""

from __future__ import annotations

import random
import time

from nanoleaf_client import NanoleafClient
from nanoleaf_config import load_config

try:
    import numpy as np
    import sounddevice as sd

    HAS_AUDIO_DEPS = True
except Exception:
    HAS_AUDIO_DEPS = False


def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def map_level_to_hue(level: float) -> int:
    """Map loudness (0..1) to hue (blue -> red)."""
    return clamp(int(240 - (240 * level)), 0, 360)


def map_level_to_brightness(level: float) -> int:
    """Map loudness (0..1) to brightness (20..100)."""
    return clamp(int(20 + (80 * level)), 0, 100)


def run_microphone_mode(client: NanoleafClient, duration_seconds: int = 30) -> None:
    """Read microphone loudness and map to Nanoleaf color/brightness."""
    if not HAS_AUDIO_DEPS:
        print("Microphone mode needs packages: sounddevice and numpy")
        print("Install with: pip install sounddevice numpy")
        return

    sample_rate = 16000
    block_size = 1024
    start_time = time.time()

    client.power_on()
    print("Microphone mode running. Make noise to change lights.")
    print("Press Ctrl+C to stop early.\n")

    with sd.InputStream(samplerate=sample_rate, channels=1, blocksize=block_size) as stream:
        while (time.time() - start_time) < duration_seconds:
            block, _ = stream.read(block_size)
            rms = float(np.sqrt(np.mean(block**2)))

            # Adjust sensitivity here. Higher multiplier reacts to quieter sounds.
            level = min(1.0, rms * 12.0)

            hue = map_level_to_hue(level)
            brightness = map_level_to_brightness(level)

            client.set_color(hue=hue, sat=100, brightness=brightness)
            print(f"level={level:.3f} hue={hue} brightness={brightness}")
            time.sleep(0.05)


def run_simulator_mode(client: NanoleafClient, steps: int = 80) -> None:
    """Fallback mode when microphone packages are not installed."""
    client.power_on()
    print("Simulator mode running (random loudness values).")

    for _ in range(steps):
        level = random.random()
        hue = map_level_to_hue(level)
        brightness = map_level_to_brightness(level)
        client.set_color(hue=hue, sat=100, brightness=brightness)
        print(f"sim_level={level:.3f} hue={hue} brightness={brightness}")
        time.sleep(0.08)


def main() -> None:
    client = NanoleafClient(load_config(require_token=True))

    print("Choose mode:")
    print("1) Microphone mode (real audio input)")
    print("2) Simulator mode (no extra packages)")
    choice = input("Enter 1 or 2 [2]: ").strip() or "2"

    if choice == "1":
        run_microphone_mode(client, duration_seconds=30)
    else:
        run_simulator_mode(client, steps=80)

    print("Done.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped by user.")
    except Exception as exc:
        print("Error:", exc)
