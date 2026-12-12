# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

# These flags, which a set from another project lacks, are drawn by Flagpole in
# the set's style. Each set's LICENSE lists them.

from __future__ import annotations

import math

from canvas import PENTAGRAM

# A Twemoji flag is 36x26 at y 5, with corners of radius 4.
TWEMOJI_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36">{}</svg>'


# Twemoji writes coordinates with at most three decimals.
def num(v: float) -> str:
    return f"{v:.3f}".rstrip("0").rstrip(".")


def star(cx: float, cy: float, r: float) -> str:
    points = []
    for k in range(10):
        a = k * math.pi / 5
        rad = r * PENTAGRAM if k % 2 else r
        points.append(f"{num(cx + rad * math.sin(a))} {num(cy - rad * math.cos(a))}")
    return "M" + "L".join(points) + "z"


# The canton is square and half the flag high.
def twemoji_epo() -> str:
    green, white = "#090", "#EEE"
    return TWEMOJI_SVG.format(
        f'<path fill="{green}" d="M32 5H13v13H0v9c0 2.209 1.791 4 4 4h28c2.209 0 '
        '4-1.791 4-4V9c0-2.209-1.791-4-4-4z"/>'
        f'<path fill="{white}" d="M13 5H4C1.791 5 0 6.791 0 9v9h13V5z"/>'
        f'<path fill="{green}" d="{star(6.5, 11.5, 4)}"/>'
    )


FLAGS = {
    "twemoji": {"epo": ("Esperanto", twemoji_epo)},
}


# The set gets the flags it lacks, and the caller the credit line that lists
# them.
def add(set_id: str, files: dict[str, bytes], wanted: set[str]) -> list[str]:
    missing = sorted(wanted - {name.removesuffix(".svg") for name in files})
    drawers = FLAGS.get(set_id, {})
    if undrawn := [name for name in missing if name not in drawers]:
        raise ValueError(f"no flag for {', '.join(undrawn)}: draw them in generated.py")
    for name in missing:
        files[f"{name}.svg"] = drawers[name][1]().encode()
    if not missing:
        return []
    listed = ", ".join(f"{name}.svg ({drawers[name][0]})" for name in missing)
    return [
        f"Not from the project: {listed}, drawn in its style by Flagpole's tools/flags."
    ]
