# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The two Breeze sets, in the style of the stock Breeze icon theme: plain
flags drawn on the pixel grid of each icon size, emblems too detailed to draw
taken from the Twemoji set, and colors moved to the Breeze palette."""

from __future__ import annotations

import twemoji
from canvas import FLAG_SIZES, Canvas
from flags import SPECS
from svgfile import node_box
from svgpath import parse_path, subpaths
from upstream import TWEMOJI, Files, license_file

# The icon sizes drawn; Flagpole picks the closest one.
SIZES = (16, 22, 32)

# The same flags, square or rounded. The corner radius is a fraction of the
# width of a rectangular flag at each size, so that square flags are rounded
# alike.
SETS = (
    ("breeze", 0.0),
    ("breeze-rounded", 4 / 36),  # as on Twemoji flags: a radius of 4 on a flag 36 wide
)

CREDITS = [
    "Breeze flags, drawn for Flagpole by tools/flags",
    "Copyright 2026 Maxim Altoukhov",
    f"Emblems adapted from Twemoji {TWEMOJI}, https://github.com/jdecked/twemoji",
    "Copyright 2019 Twitter, Inc and other contributors",
    "Copyright 2024 jdecked and other contributors",
    "Licensed under CC-BY 4.0. Twemoji emblems are rescaled and recolored to the Breeze palette.",
]


def make() -> dict[str, Files]:
    """Both sets, by id."""
    ccby = twemoji.license_text()
    missing = sorted(
        f.stem for f in twemoji.directory.glob("*.svg") if f.stem not in SPECS
    )
    if missing:
        raise ValueError(
            f"no Breeze flag for {', '.join(missing)}: add them to flags.py"
        )
    sets: dict[str, Files] = {set_id: {} for set_id, _ in SETS}
    for code, spec in sorted(SPECS.items()):
        for size in SIZES:
            c = Canvas(code, size, spec.square)
            spec.draw(c)
            for set_id, radius in SETS:
                sets[set_id][f"{size}/{code}.svg"] = c.svg(
                    radius * FLAG_SIZES[size][0]
                ).encode()
    for files in sets.values():
        files["LICENSE"] = license_file(CREDITS, ccby).encode()
    return sets


def dump(code: str) -> None:
    """Lists a Twemoji flag's top-level elements, for writing flags.py."""
    for i, n in enumerate(twemoji.elements(code)):
        b = node_box(n)
        info = ""
        if n.name == "path":
            info = f" subpaths={len(subpaths(parse_path(n.attrs.get('d', ''))))}"
        fill = n.attrs.get("fill", "")
        print(
            f"{i:2d} {n.name:<7} fill={fill:<8} box={b.x0:5.1f},{b.y0:5.1f}-{b.x1:5.1f},{b.y1:5.1f}{info}"
        )
