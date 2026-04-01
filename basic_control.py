# basic_control.py
"""
Simple tests:
- Turn Nanoleaf on/off
- Change brightness
"""

from nanoleaf_client import NanoleafClient
from nanoleaf_config import load_config


if __name__ == "__main__":
    try:
        client = NanoleafClient(load_config(require_token=True))

        print("1) Turning ON")
        client.power_on()

        input("Press Enter to set brightness to 30... ")
        client.set_brightness(30)

        input("Press Enter to set brightness to 80... ")
        client.set_brightness(80)

        input("Press Enter to turn OFF... ")
        client.power_off()
    except Exception as e:
        print("❌ Error:", e)
