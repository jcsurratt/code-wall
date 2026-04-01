"""
touch_listener_demo.py

Listen for Nanoleaf touch events (if supported) using the /events stream.

Why this script is useful in class:
- It shows long-running network streams.
- It demonstrates parsing incoming event data.
- It can be a starting point for touch-driven games.

Run:
    python touch_listener_demo.py
"""

from __future__ import annotations

import json
from typing import Any

import requests

from nanoleaf_config import load_config


def _try_parse_json(line: str) -> Any:
    """Try to parse a JSON object from a line; return raw line on failure."""
    try:
        return json.loads(line)
    except json.JSONDecodeError:
        return line


def listen_touch_events() -> None:
    """Open /events?id=4 and print touch event messages as they arrive."""
    config = load_config(require_token=True)
    url = f"{config.auth_base_url}/events?id=4"

    print("Connecting to touch event stream...")
    print("Press Ctrl+C to stop.\n")

    # stream=True keeps the HTTP connection open for server-sent event data.
    with requests.get(
        url,
        stream=True,
        timeout=(config.timeout_seconds, 60),
    ) as response:
        response.raise_for_status()

        for raw_line in response.iter_lines(decode_unicode=True):
            if raw_line is None:
                continue

            line = raw_line.strip()
            if not line:
                continue

            parsed = _try_parse_json(line)
            print(parsed)


if __name__ == "__main__":
    try:
        listen_touch_events()
    except KeyboardInterrupt:
        print("\nStopped by user.")
    except Exception as exc:
        print("Could not read touch events:", exc)
        print("Tip: Some devices expose touch only on /events stream, and format can vary by firmware.")
