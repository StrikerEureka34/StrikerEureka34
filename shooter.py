"""Gives the space shooter the same colours as the Christmas tree.

    python shooter.py dist
"""

import sys
import xml.dom.minidom
from pathlib import Path


SHIP_LIGHT = "#0969da"
SHIP_DARK = "#58a6ff"

LIGHT_COLOURS = {
    SHIP_LIGHT: "#d3303a",
    "#cf222e": "#1b7fb5",
    "#9be9a8": "#a9dcc3",
    "#40c463": "#2f9d6d",
    "#30a14e": "#e6b23c",
    "#216e39": "#c98a00",
}

DARK_COLOURS = {
    SHIP_DARK: "#ff5a5f",
    "#ff7b72": "#8fe3ff",
    "#0e4429": "#14563f",
    "#006d32": "#1f9d6a",
    "#26a641": "#e0a93a",
    "#39d353": "#ffd76a",
}

# For people who have animations turned off: a parked ship and a full graph.
STILL_VERSION = """
@media (prefers-reduced-motion: reduce) {
  .c, .ship, .flame { animation: none !important }
  .ship { transform: translate(0, 74px) }
  .b, .fx { display: none }
}
"""


def recolour(path, colours, ship_colour):
    svg = path.read_text(encoding="utf-8")

    # If the ship isn't where we expect it, the drawing has changed.
    if ship_colour not in svg:
        sys.exit(f"{path} doesn't look like the space shooter")

    for old, new in colours.items():
        svg = svg.replace(old, new)

    svg = svg.replace("</style>", STILL_VERSION + "</style>", 1)

    xml.dom.minidom.parseString(svg.encode())
    path.write_text(svg, encoding="utf-8")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)

    folder = Path(sys.argv[1])

    recolour(folder / "space-shooter.svg", LIGHT_COLOURS, SHIP_LIGHT)
    recolour(folder / "space-shooter-dark.svg", DARK_COLOURS, SHIP_DARK)

    print("space shooter recoloured")


if __name__ == "__main__":
    main()
