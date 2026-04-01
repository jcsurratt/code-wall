# color_cycle.py
"""
Cycles through different hues on the Nanoleaf panels.

Note: This changes the global "solid color" state, not per-panel effects.
"""

import time
from nanoleaf_client import NanoleafClient
from nanoleaf_config import load_config


def main() -> None:
    print("Starting hue cycle. Press Ctrl+C to stop.\n")
    client = NanoleafClient(load_config(require_token=True))
    try:
        while True:
            for hue in range(0, 360, 30):  # step around the color wheel
                client.set_color(hue, sat=100, brightness=70)
                print(f"Set hue={hue}, sat=100, brightness=70")
                time.sleep(1.0)
    except KeyboardInterrupt:
        print("\nStopping and turning panels back on with white light.")
        client.set_color(0, sat=0, brightness=50)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("❌ Error setting color:", e)
