import time

from nanoleaf_client import NanoleafClient
from nanoleaf_config import load_config


def main() -> None:
    client = NanoleafClient(load_config(require_token=True))

    # Turn the panels on before starting the demo
    client.power_on()

    # This list stores several brightness values in order.
    levels = [100, 100, 20, 20, 100, 100]

    print("Starting Python list demo...")
    print("Brightness pattern:", levels)

    for level in levels:
        print("Setting brightness to:", level)
        client.set_brightness(level)
        time.sleep(5)

    print("Demo complete.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("❌ Error running list demo:", e)
