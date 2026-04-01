import json
from nanoleaf_client import NanoleafClient
from nanoleaf_config import load_config


def get_panel_layout():
    client = NanoleafClient(load_config(require_token=True))
    layout = client.get_panel_layout()

    print("\n=== PANEL LAYOUT ===")
    for panel in layout:
        print(
            f"Panel ID: {panel.get('panelId')} | x={panel.get('x')} y={panel.get('y')} orientation={panel.get('o')}")

    with open("panel_layout_output.json", "w") as f:
        json.dump(layout, f, indent=2)

    print("\nSaved to panel_layout_output.json")


if __name__ == "__main__":
    try:
        get_panel_layout()
    except Exception as e:
        print("❌ Error getting panel layout:", e)
