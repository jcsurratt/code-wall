# effects_test.py
"""
List all available effects and let you select one by name.
"""

from nanoleaf_client import NanoleafClient
from nanoleaf_config import load_config


if __name__ == "__main__":
    try:
        client = NanoleafClient(load_config(require_token=True))

        effects = client.list_effects()
        print("🎨 Available effects:")
        for name in effects:
            print(" -", name)

        if not effects:
            raise SystemExit(0)

        print()
        choice = input("Type the name of an effect to activate: ").strip()
        if choice:
            client.set_effect(choice)
            print(f"✅ Effect changed to: {choice}")
    except Exception as e:
        print("❌ Error getting effects list or setting effect:", e)
