# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import math
from typing import NamedTuple

# The palette has the colors of the stock Breeze color schemes
# (/usr/share/color-schemes/Breeze*.colors), which the colorful icons of the
# Breeze icon theme also use. Every flag color moves to one of them.
#
# White becomes Cardboard Gray, not Paper White: Breeze icons draw white
# surfaces, such as the paper of document icons, light gray with a lighter
# top edge.
BREEZE_NEUTRALS = {
    "Cardboard Gray": "#eff0f1",
    "Alternate Gray": "#bdc3c7",
    "Coastal Fog": "#7f8c8d",
    "Icon Gray": "#4d4d4d",
    "Charcoal Gray": "#31363b",
    "Shade Black": "#232629",
}
BREEZE_COLORS = {
    "Icon Red (negative text)": "#da4453",
    "Negative text (Breeze Classic)": "#e74c3c",
    "Negative text, darker variant": "#b03745",
    "Beware Orange (neutral text)": "#f67400",
    "Neutral text, darker variant": "#c65c00",
    "Icon Yellow": "#fdbc4b",
    "Positive text (Breeze Classic)": "#2ecc71",
    "Noble Fir (positive text)": "#27ae60",
    "Positive text, darker variant": "#176839",
    "Hover Blue (Breeze Classic)": "#93cee9",
    "Plasma Blue (focus, selection)": "#3daee9",
    "Icon Blue": "#1d99f3",
    "Abyss Blue (links)": "#2980b9",
    "Alternate selection background (Breeze Dark)": "#1e5774",
    "Visited links": "#9b59b6",
}


class Lab(NamedTuple):
    lightness: float
    a: float
    b: float

    def chroma(self) -> float:
        return math.hypot(self.a, self.b)


def _hex_rgb(hex_color: str) -> tuple[float, float, float]:
    v = int(hex_color[1:], 16)
    return (v >> 16 & 0xFF) / 255, (v >> 8 & 0xFF) / 255, (v & 0xFF) / 255


def _linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


# Oklab is Björn Ottosson's perceptual color space:
# https://bottosson.github.io/posts/oklab/.
def oklab(hex_color: str) -> Lab:
    r, g, b = (_linear(c) for c in _hex_rgb(hex_color))
    l_ = math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return Lab(
        0.2104542553 * l_ + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l_ - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l_ + 0.7827717662 * m - 0.8086757660 * s,
    )


# Lightness weighs half as much as hue and chroma, so that a dark blue becomes
# a darker or lighter blue rather than a gray.
def color_distance(p: Lab, q: Lab) -> float:
    return math.sqrt(
        0.25 * (p.lightness - q.lightness) * (p.lightness - q.lightness)
        + (p.a - q.a) * (p.a - q.a)
        + (p.b - q.b) * (p.b - q.b)
    )


# Grays move only to neutrals, and all other colors only to colors.
def candidates(c: Lab) -> list[str]:
    palette = BREEZE_NEUTRALS if c.chroma() < 0.04 else BREEZE_COLORS
    return list(palette.values())


# The major colors (fields, stripes, plain shapes) get distinct palette colors,
# so that they stay apart; the minor ones (emblem details) may merge. Pins
# force a color.
def map_colors(
    major: list[str], minor: list[str], pins: dict[str, str]
) -> dict[str, str]:
    out = dict(pins)
    taken = set(pins.values())
    pairs = [
        (c, p, color_distance(oklab(c), oklab(p)))
        for c in major
        if c not in out
        for p in candidates(oklab(c))
    ]
    pairs.sort(key=lambda pair: pair[2])
    for src, dst, _ in pairs:
        if src not in out and dst not in taken:
            out[src] = dst
            taken.add(dst)
    for c in major + minor:
        if c in out:
            continue
        best, best_d = c, math.inf
        for p in candidates(oklab(c)):
            if (d := color_distance(oklab(c), oklab(p))) < best_d:
                best, best_d = p, d
        out[c] = best
    return out
