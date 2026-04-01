"""Render simple bit art on the Nanoleaf wall.

Panel grid is derived directly from the device's coordinate data:
  - Row 0 = topmost panels (highest y in Nanoleaf coordinates).
  - Col 0 = leftmost panels (lowest x).
  - The controller panel (shapeType 12) is excluded — it does not emit light.
  - Cells with no panel are ignored when rendering.

Physical coordinate layout (top → bottom).
Each row lists which x-column indices have a panel:

  row 0  y=986  cols: 3 5 7
  row 1  y=928  cols: 2 4 6
  row 2  y=890  cols: 0          ← corner outlier (shapeType 8)
  row 3  y=870  cols: 1 3 5 7
  row 4  y=812  cols: 2 4 6
  row 5  y=754  cols: 3 5 7
  row 6  y=696  cols: 2 4 6
  row 7  y=638  cols: 1 3 5 7
  row 8  y=580  cols: 2 4 6
  row 9  y=522  cols: 1 3 5 7
  row10  y=464  cols: 2 4 6
  row11  y=406  cols: 1 3
  row12  y=348  cols: 0 2
  row13  y=232  cols: 0
  row14  y=116  cols: 0
  row15  y=58   cols: 1
  row16  y=0    cols: 0

x-column index → physical x coordinate:
  col 0=0  col 1=100  col 2=201  col 3=301
  col 4=402  col 5=502  col 6=603  col 7=703
"""

from __future__ import annotations

import time

from nanoleaf_client import NanoleafClient
from nanoleaf_config import load_config


# ---------------------------------------------------------------------------
# Art patterns — 17 rows × 8 cols matching the physical coordinate grid.
#
#   '#' = lit panel   '.' = panel off   (positions with no panel are ignored)
#   Each row must be exactly 8 characters wide.
# ---------------------------------------------------------------------------

# Heart — fills the upper body and narrows to a single point.
HEART_ART = [
    "...#...#",   # row 0  (y=986): left bump col 3, right bump col 7
    "..#...#.",   # row 1  (y=928): bumps widen; center gap left dark at col 4
    "........",   # row 2  (y=890): corner outlier — keep dark
    ".#.#.#.#",   # row 3  (y=870): all 4 — bumps merge into upper body
    "..#.#.#.",   # row 4  (y=812): all 3 — body
    "...#.#.#",   # row 5  (y=754): all 3 — body
    "..#.#.#.",   # row 6  (y=696): all 3 — body
    "...#.#..",   # row 7  (y=638): cols 3 & 5 — narrowing
    "....#...",   # row 8  (y=580): col 4 only — bottom point
    "........",   # row 9  (y=522): dark (below point)
    "........",   # row10  (y=464): dark
    "........",   # row11  (y=406): dark — tail
    "........",   # row12  (y=348): dark — tail
    "........",   # row13  (y=232): dark — tail
    "........",   # row14  (y=116): dark — tail
    "........",   # row15  (y=58):  dark — tail
    "........",   # row16  (y=0):   dark — tail
]

# Space Invader — classic shape in the upper body area.
SPACE_INVADER_ART = [
    "...#.#..",   # row 0: antennae at cols 3 and 5
    "..#.#.#.",   # row 1: top of head — all 3
    "........",   # row 2: corner outlier — dark
    ".#.#.#.#",   # row 3: full head (ears + face, all 4)
    "..#...#.",   # row 4: eye wells dark at center (cols 2 and 6 lit)
    "...#.#.#",   # row 5: body — all 3
    "..#...#.",   # row 6: feet outer (cols 2 and 6)
    ".#.....#",   # row 7: feet tips (cols 1 and 7)
    "........",   # row 8: dark
    "........",   # row 9: dark
    "........",   # row10: dark
    "........",   # row11: dark
    "........",   # row12: dark
    "........",   # row13: dark
    "........",   # row14: dark
    "........",   # row15: dark
    "........",   # row16: dark
]

ART_LIBRARY = {
    "1": ("Heart", HEART_ART, (255, 40, 90)),
    "2": ("Space Invader", SPACE_INVADER_ART, (80, 255, 120)),
}


# ---------------------------------------------------------------------------
# Grid construction
# ---------------------------------------------------------------------------

def build_panel_grid(panels: list[dict]) -> tuple[list[list[int | None]], int, int]:
    """Map each panel to its exact coordinate position in a 2-D grid.

    Row 0 corresponds to the physically highest panels (max y).
    Col 0 corresponds to the physically leftmost panels (min x).
    The controller panel (shapeType 12) is excluded from the grid.
    """
    usable = [p for p in panels if p.get("shapeType") != 12]

    x_vals = sorted(set(p["x"] for p in usable))
    y_vals = sorted(set(p["y"] for p in usable),
                    reverse=True)  # high y → row 0

    rows = len(y_vals)
    cols = len(x_vals)
    grid: list[list[int | None]] = [[None] * cols for _ in range(rows)]

    for panel in usable:
        row = y_vals.index(panel["y"])
        col = x_vals.index(panel["x"])
        grid[row][col] = panel["panelId"]

    return grid, rows, cols


# ---------------------------------------------------------------------------
# Rendering helpers
# ---------------------------------------------------------------------------

def preview_art(art: list[str], grid: list[list[int | None]]) -> None:
    """Print a terminal preview of how the art will look on the wall."""
    print("\n=== Art Preview ===")
    for row_idx, art_row in enumerate(art):
        if row_idx >= len(grid):
            break
        cells: list[str] = []
        for col_idx, cell in enumerate(art_row):
            panel_id = grid[row_idx][col_idx] if col_idx < len(
                grid[row_idx]) else None
            if panel_id is None:
                cells.append("   ")
            elif cell == "#":
                cells.append("###")
            else:
                cells.append(" . ")
        print("".join(cells))
    print("# = lit,  . = dark panel,  blank = no panel\n")


def map_art_to_panels(
    art: list[str],
    grid: list[list[int | None]],
    color: tuple[int, int, int],
) -> list[tuple[int, int, int, int]]:
    """Return (panel_id, r, g, b) for every panel, lit or dark."""
    red, green, blue = color
    panel_colors: list[tuple[int, int, int, int]] = []
    for row_idx, art_row in enumerate(art):
        if row_idx >= len(grid):
            break
        for col_idx, cell in enumerate(art_row):
            if col_idx >= len(grid[row_idx]):
                break
            panel_id = grid[row_idx][col_idx]
            if panel_id is None:
                continue
            if cell == "#":
                panel_colors.append((panel_id, red, green, blue))
            else:
                panel_colors.append((panel_id, 0, 0, 0))
    return panel_colors


# ---------------------------------------------------------------------------
# User interaction
# ---------------------------------------------------------------------------

def choose_art() -> tuple[str, list[str], tuple[int, int, int]]:
    print("Available art:")
    for key, (name, _, _) in ART_LIBRARY.items():
        print(f"  {key}) {name}")
    selection = input("Choose art to render [1-2]: ").strip() or "1"
    if selection not in ART_LIBRARY:
        raise ValueError(f"Invalid selection '{selection}'. Choose 1 or 2.")
    return ART_LIBRARY[selection]


def main() -> None:
    client = NanoleafClient(load_config(require_token=True))
    panels = client.get_panel_layout()
    panel_grid, rows, cols = build_panel_grid(panels)

    art_name, art, color = choose_art()
    preview_art(art, panel_grid)

    input(f"Press Enter to render {art_name}... ")

    print("Turning all panels off before rendering...")
    client.power_on()
    client.clear_panels()
    time.sleep(1)

    panel_colors = map_art_to_panels(art, panel_grid, color)
    client.render_static_panels(panel_colors)

    print(f"Rendered {art_name}.")
    input("Press Enter to turn panels off and exit... ")
    client.clear_panels()
    client.power_off()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("❌ Error rendering bit art:", e)
