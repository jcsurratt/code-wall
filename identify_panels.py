import time
from nanoleaf_client import NanoleafClient
from nanoleaf_config import load_config


GRID_COLS = 10   # console columns (x axis)
GRID_ROWS = 12   # console rows (y axis)
CELL_W = 6       # chars wide per grid cell


def print_panel_map(panels: list[dict]) -> None:
    """Print a scaled ASCII grid of panel positions with their IDs."""
    if not panels:
        return

    xs = [p["x"] for p in panels]
    ys = [p["y"] for p in panels]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    x_range = max(x_max - x_min, 1)
    y_range = max(y_max - y_min, 1)

    # Map each panel to a grid cell
    grid: dict[tuple[int, int], int] = {}
    for p in panels:
        col = round((p["x"] - x_min) / x_range * (GRID_COLS - 1))
        # Invert y so top of wall = top of console
        row = round((y_max - p["y"]) / y_range * (GRID_ROWS - 1))
        grid[(row, col)] = p["panelId"]

    separator = "+" + ("-" * CELL_W + "+") * GRID_COLS
    print("\n=== Panel Layout Map ===")
    print(separator)
    for row in range(GRID_ROWS):
        cells = []
        for col in range(GRID_COLS):
            pid = grid.get((row, col))
            cells.append(f"{pid:^{CELL_W}}" if pid else " " * CELL_W)
        print("|" + "|".join(cells) + "|")
        print(separator)
    print("(Numbers are panel IDs; position is approximate)\n")


def main():
    client = NanoleafClient(load_config(require_token=True))
    panels = client.get_panel_layout()
    panel_ids = [p["panelId"] for p in panels if "panelId" in p]

    print_panel_map(panels)

    print("Turning all panels off before starting...")
    client.power_off()
    time.sleep(1)

    print("Cycling through panels (each lights up red for 1.5 seconds)...")
    for pid in panel_ids:
        print(f"  Lighting panel {pid}")
        try:
            client.highlight_panel(pid)
        except Exception as e:
            print(f"  Skipping panel {pid}: {e}")
            continue
        time.sleep(1.5)

    print("\nCycle complete.")
    input("Press Enter to turn panels off and exit... ")
    client.power_off()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("❌ Error identifying panels:", e)
