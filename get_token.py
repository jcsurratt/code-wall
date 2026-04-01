# get_token.py
"""
Run this WHILE the Nanoleaf controller is in pairing mode
(hold the power button ~5–7 seconds until it starts flashing).

It will print out your auth_token. You only need to do this once.
"""

import requests

from nanoleaf_client import request_token as request_new_token
from nanoleaf_config import load_config


def request_token() -> None:
    try:
        config = load_config(require_token=False)
        data = request_new_token(config)
        print("Response JSON:", data)
        print()
        print("✅ Your auth token is:", data.get("auth_token"))
        print("👉 Save this token and use it in the other scripts.")
    except requests.exceptions.HTTPError as e:
        print("❌ HTTP error:", e)
        print("If you see 401/403, the controller was not in pairing mode.")
    except requests.exceptions.RequestException as e:
        print("❌ Network error:", e)
        print("Check that you're on the same Wi-Fi and the IP is correct.")


if __name__ == "__main__":
    try:
        request_token()
    except ValueError as e:
        print("❌ Configuration error:", e)
