"""
student_examples.py

Beginner-friendly Nanoleaf examples for classroom demos.

What students can change quickly:
- ONE_PANEL_ID (pick a different panel)
- RGB values (try new colors)
- Flash speed and number of flashes
- Odd/even color patterns

Teacher mode:
- Update constants below to set class-wide defaults and limits

Run:
    python student_examples.py
"""

from __future__ import annotations

import random
import time

from nanoleaf_client import NanoleafClient
from nanoleaf_config import load_config


# Change this to a panel ID your wall actually has.
# Tip: run identify_panels.py to discover panel IDs.
ONE_PANEL_ID = 123

# Teacher Mode Settings (easy to edit in one place)
DEFAULT_FLASH_COUNT = 12
DEFAULT_FLASH_DELAY_SECONDS = 0.12
MIN_FLASH_COUNT = 1
MAX_FLASH_COUNT = 200
MIN_FLASH_DELAY_SECONDS = 0.02
MAX_FLASH_DELAY_SECONDS = 5.0
AUTO_CLEAR_ON_EXIT = True


def ask_int(prompt: str, default: int, minimum: int = 0, maximum: int = 255) -> int:
    """Ask for an integer with a default and safe min/max range."""
    raw = input(f"{prompt} [{default}]: ").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        print(f"Invalid number. Using default {default}.")
        return default
    return max(minimum, min(maximum, value))


def ask_float(prompt: str, default: float, minimum: float = 0.02, maximum: float = 5.0) -> float:
    """Ask for a decimal number with a default and safe min/max range."""
    raw = input(f"{prompt} [{default}]: ").strip()
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError:
        print(f"Invalid number. Using default {default}.")
        return default
    return max(minimum, min(maximum, value))


def ask_color(default_r: int = 255, default_g: int = 255, default_b: int = 255) -> tuple[int, int, int]:
    """Ask the student for an RGB color."""
    print("Enter a color using RGB values from 0 to 255.")
    red = ask_int("Red", default_r, 0, 255)
    green = ask_int("Green", default_g, 0, 255)
    blue = ask_int("Blue", default_b, 0, 255)
    return red, green, blue


def set_one_panel_color(client: NanoleafClient, panel_id: int, r: int, g: int, b: int) -> None:
    """Light one panel with a solid RGB color."""
    client.power_on()
    client.highlight_panel(panel_id, r, g, b)


def flash_all_panels(
    client: NanoleafClient,
    r: int = 255,
    g: int = 255,
    b: int = 255,
    flash_count: int = DEFAULT_FLASH_COUNT,
    flash_delay_seconds: float = DEFAULT_FLASH_DELAY_SECONDS,
) -> None:
    """Flash all panels on/off in sync."""
    panel_ids = client.get_panel_ids()
    if not panel_ids:
        print("No panels were found.")
        return

    client.power_on()

    # We send one request containing every panel so the flash is synchronized.
    color_on = [(panel_id, r, g, b) for panel_id in panel_ids]
    off = [(panel_id, 0, 0, 0) for panel_id in panel_ids]

    for _ in range(flash_count):
        client.render_static_panels(color_on, transition_units=1)
        time.sleep(flash_delay_seconds)
        client.render_static_panels(off, transition_units=1)
        time.sleep(flash_delay_seconds)


def set_odd_even_colors(
    client: NanoleafClient,
    odd_color: tuple[int, int, int],
    even_color: tuple[int, int, int],
) -> None:
    """Color odd panel IDs one color and even panel IDs another color."""
    panel_ids = client.get_panel_ids()
    if not panel_ids:
        print("No panels were found.")
        return

    client.power_on()
    panel_colors: list[tuple[int, int, int, int]] = []

    for panel_id in panel_ids:
        if panel_id % 2 == 0:
            r, g, b = even_color
        else:
            r, g, b = odd_color
        panel_colors.append((panel_id, r, g, b))

    client.render_static_panels(panel_colors, transition_units=3)


def flash_random_colors(
    client: NanoleafClient,
    flash_count: int = DEFAULT_FLASH_COUNT,
    flash_delay_seconds: float = DEFAULT_FLASH_DELAY_SECONDS,
) -> None:
    """Flash all panels using a new random color each flash."""
    panel_ids = client.get_panel_ids()
    if not panel_ids:
        print("No panels were found.")
        return

    client.power_on()
    off = [(panel_id, 0, 0, 0) for panel_id in panel_ids]

    for _ in range(flash_count):
        r = random.randint(0, 255)
        g = random.randint(0, 255)
        b = random.randint(0, 255)
        random_color = [(panel_id, r, g, b) for panel_id in panel_ids]

        client.render_static_panels(random_color, transition_units=1)
        time.sleep(flash_delay_seconds)
        client.render_static_panels(off, transition_units=1)
        time.sleep(flash_delay_seconds)


def print_menu() -> None:
    """Display a simple command menu for students."""
    print("\nChoose an example:")
    print("1) Set ONE panel to a chosen color")
    print("2) Flash ALL panels with chosen color/speed")
    print("3) Set ODD/EVEN panel colors")
    print("4) Clear panels")
    print("5) Exit")
    print("6) Flash random color each time")


def main() -> None:
    """Run an interactive classroom menu."""
    client = NanoleafClient(load_config(require_token=True))

    while True:
        print_menu()
        choice = input("Enter choice (1-6): ").strip()

        if choice == "1":
            panel_id = ask_int("Panel ID", ONE_PANEL_ID, 1, 999999)
            r, g, b = ask_color(0, 80, 255)
            set_one_panel_color(client, panel_id, r, g, b)
            print(f"Set panel {panel_id} to RGB({r}, {g}, {b}).")

        elif choice == "2":
            r, g, b = ask_color(255, 255, 255)
            flash_count = ask_int(
                "How many flashes", DEFAULT_FLASH_COUNT, MIN_FLASH_COUNT, MAX_FLASH_COUNT)
            flash_delay = ask_float(
                "Delay in seconds (smaller = faster)",
                DEFAULT_FLASH_DELAY_SECONDS,
                MIN_FLASH_DELAY_SECONDS,
                MAX_FLASH_DELAY_SECONDS,
            )
            flash_all_panels(client, r, g, b, flash_count, flash_delay)
            print("Done flashing all panels.")

        elif choice == "3":
            print("Choose ODD panel color:")
            odd_color = ask_color(255, 0, 0)
            print("Choose EVEN panel color:")
            even_color = ask_color(0, 0, 255)
            set_odd_even_colors(client, odd_color, even_color)
            print("Applied odd/even colors.")

        elif choice == "4":
            client.clear_panels()
            print("Cleared panels.")

        elif choice == "5":
            if AUTO_CLEAR_ON_EXIT:
                client.clear_panels()
            print("Goodbye.")
            break

        elif choice == "6":
            flash_count = ask_int(
                "How many flashes", DEFAULT_FLASH_COUNT, MIN_FLASH_COUNT, MAX_FLASH_COUNT)
            flash_delay = ask_float(
                "Delay in seconds (smaller = faster)",
                DEFAULT_FLASH_DELAY_SECONDS,
                MIN_FLASH_DELAY_SECONDS,
                MAX_FLASH_DELAY_SECONDS,
            )
            flash_random_colors(client, flash_count, flash_delay)
            print("Done flashing random colors.")

        else:
            print("Please enter 1, 2, 3, 4, 5, or 6.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Error:", exc)
