# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drawing one flag at one icon size, and writing it out as a Breeze icon."""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import twemoji
from palette import map_colors
from svgfile import Node, node_box, write_node
from svgpath import (
    Box,
    empty_box,
    format_path,
    num,
    parse_path,
    round_half_away,
    subpaths,
)

Point = tuple[float, float]

# The flag's rectangle, in pixels, for each icon size: about as big as the
# Breeze status icons beside it in the system tray (the Wi-Fi icon is 20x16 at
# 22), so that the label badge leaves enough of it in view, and with thirds
# landing on whole pixels where possible. An odd margin leaves the flag half a
# pixel off center.
FLAG_SIZES = {16: (15, 10), 22: (21, 15), 32: (30, 21)}

# The inner radius of a regular five-pointed star.
PENTAGRAM = 0.381966

# Lighting of Breeze colorful icons, as on the paper of the document icons:
# lighter at the top, a lighter top edge, and a 1 px hard shadow along the
# bottom edge.
LIGHT_TOP = 0.2  # white overlay at the top edge, fading out downwards
HIGHLIGHT_TOP = 0.4  # white overlay of the top pixel row
SHADOW_BOTTOM = 0.2  # black overlay of the bottom pixel row

FILL = re.compile(r'fill="(#[0-9a-f]{6})"')


def snap_in(start: float, length: float, pos: float) -> float:
    """Rounds a position in [start, start+length] to a whole pixel,
    symmetrically around the middle, so that mirrored edges stay mirrored."""
    rel = pos - start
    if rel > length / 2:
        return start + length - round_half_away(length - rel)
    return start + round_half_away(rel)


def stripes(start: float, length: float, ratios: Sequence[float]) -> list[float]:
    """Splits [start, start+length] by ratios and returns the boundaries, on
    whole pixels if that keeps every stripe within 0.6 px or a quarter of its
    width, exact otherwise."""
    n = len(ratios)
    total = 0.0
    for r in ratios:
        total += r
    ideal = [start]
    cum = 0.0
    for r in ratios:
        cum += r
        ideal.append(start + cum / total * length)
    snap = [snap_in(start, length, p) for p in ideal]

    def height(i: int) -> float:
        return snap[i + 1] - snap[i]

    # Give stripes that rounded away one pixel, taken from a neighbor: the
    # outer one, so that symmetric flags stay symmetric.
    for i in range(n):
        if height(i) > 0:
            continue
        prev = height(i - 1) if i > 0 else -1.0
        nxt = height(i + 1) if i < n - 1 else -1.0
        lower = ideal[i] + ideal[i + 1] > 2 * start + length
        if lower and nxt >= 2 and nxt >= prev:
            snap[i + 1] += 1
        elif prev >= 2 and prev >= nxt:
            snap[i] -= 1
        elif nxt >= 2:
            snap[i + 1] += 1
        else:
            return ideal
    for i in range(n):
        want = ideal[i + 1] - ideal[i]
        dev = abs(height(i) - want)
        if dev > 0.6 and dev > 0.25 * want:
            return ideal
    return snap


def snap_width(center: float, w: float) -> float:
    """Rounds a band's width to whole pixels. A band centered on the pixel
    grid gets an even width and one centered between two pixels an odd one,
    so that it stays centered."""
    wi = max(1.0, round_half_away(w))
    f = 2 * center
    if f == round_half_away(f) and math.fmod(f - wi, 2) != 0:
        if wi > 1 and w < wi:
            wi -= 1
        else:
            wi += 1
    return wi


def place(center: float, wi: float) -> tuple[float, float]:
    """Positions a band of whole-pixel width wi around center, on whole
    pixels: centered if it can be, else half a pixel off."""
    a = round_half_away(center - wi / 2)
    return a, a + wi


def _lerp_x(p: Point, q: Point, x: float) -> Point:
    t = (x - p[0]) / (q[0] - p[0])
    return x, p[1] + t * (q[1] - p[1])


def _lerp_y(p: Point, q: Point, y: float) -> Point:
    t = (y - p[1]) / (q[1] - p[1])
    return p[0] + t * (q[0] - p[0]), y


def clip_polygon(pts: list[Point], b: Box) -> list[Point]:
    """Cuts a polygon to a box (Sutherland-Hodgman)."""
    edges: list[tuple[Callable[[Point], bool], Callable[[Point, Point], Point]]] = [
        (lambda p: p[0] >= b.x0, lambda p, q: _lerp_x(p, q, b.x0)),
        (lambda p: p[0] <= b.x1, lambda p, q: _lerp_x(p, q, b.x1)),
        (lambda p: p[1] >= b.y0, lambda p, q: _lerp_y(p, q, b.y0)),
        (lambda p: p[1] <= b.y1, lambda p, q: _lerp_y(p, q, b.y1)),
    ]
    for inside, cut in edges:
        out: list[Point] = []
        for i, q in enumerate(pts):
            p = pts[i - 1]
            if inside(q) and inside(p):
                out.append(q)
            elif inside(q):
                out += [cut(p, q), q]
            elif inside(p):
                out.append(cut(p, q))
        pts = out
        if not pts:
            break
    return pts


def band(
    ax: float, ay: float, bx: float, by: float, off0: float, off1: float
) -> list[Point]:
    """The strip between perpendicular offsets off0 and off1 from the line
    through a and b, long enough to be cut to any box around them."""
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux  # to the left of a->b, i.e. down for a line going right
    ax, ay, bx, by = (
        ax - ux * length,
        ay - uy * length,
        bx + ux * length,
        by + uy * length,
    )
    return [
        (ax + nx * off0, ay + ny * off0),
        (bx + nx * off0, by + ny * off0),
        (bx + nx * off1, by + ny * off1),
        (ax + nx * off1, ay + ny * off1),
    ]


def num4(v: float) -> str:
    return f"{v:.4f}".rstrip("0").rstrip(".")


def rect_path(x: float, y: float, w: float, h: float, r: float) -> str:
    """Path data for a rectangle with corners of radius r."""
    r = min(r, min(w, h) / 2)
    if r <= 0:
        return f"M{num(x)} {num(y)}H{num(x + w)}V{num(y + h)}H{num(x)}Z"

    def arc(x: float, y: float) -> str:
        return f"A{num(r)} {num(r)} 0 0 1 {num(x)} {num(y)}"

    return (
        f"M{num(x + r)} {num(y)}H{num(x + w - r)}{arc(x + w, y + r)}"
        f"V{num(y + h - r)}{arc(x + w - r, y + h)}H{num(x + r)}{arc(x, y + h - r)}"
        f"V{num(y + r)}{arc(x + r, y)}Z"
    )


@dataclass(frozen=True)
class Sel:
    """Picks a top-level element of the Twemoji flag; start > 0 keeps only its
    subpaths from that index on."""

    i: int
    start: int = 0


def els(*indices: int) -> list[Sel]:
    return [Sel(i) for i in indices]


def rng(a: int, b: int) -> list[Sel]:
    return [Sel(i) for i in range(a, b + 1)]


def tail(i: int, start: int) -> Sel:
    return Sel(i, start)


class Canvas:
    """Draws one flag at one icon size. Drawing methods take positions
    relative to the flag (u across, v down, 0 to 1) and lengths relative to
    its height, and snap edges to whole pixels where they can."""

    def __init__(self, code: str, size: int, square: bool) -> None:
        w, h = FLAG_SIZES[size]
        if square:
            w = h
        self.code = code
        self.size = size
        self.left = float((size - w) // 2)
        self.top = float((size - h) // 2)
        self.width = float(w)
        self.height = float(h)
        self.body: list[str] = []
        self.pins: dict[str, str] = {}
        self.major: set[str] = set()  # colors of fields, stripes and plain shapes
        # For a flag that is not a rectangle: its outline (path data in
        # pixels) and the extent of its bottom edge.
        self.outline = ""
        self.bottom_x0 = self.bottom_x1 = 0.0

    def x(self, u: float) -> float:
        return self.left + u * self.width

    def y(self, v: float) -> float:
        return self.top + v * self.height

    def add(self, s: str) -> None:
        self.body.append(s)

    def pin(self, src: str, dst: str) -> None:
        """Keeps a flag color from being mapped to the palette by distance."""
        self.pins[src] = dst

    def flag_box(self) -> Box:
        return Box(self.left, self.top, self.left + self.width, self.top + self.height)

    def hs(self, colors: Sequence[str], *ratios: float) -> list[float]:
        """Draws horizontal stripes, top to bottom; returns their boundaries."""
        b = stripes(self.top, self.height, ratios or [1.0] * len(colors))
        # Each stripe runs to the bottom edge, under the next one, so that
        # stripes off the pixel grid leave no seam between them.
        for i, col in enumerate(colors):
            self.rect_px(
                self.left, b[i], self.left + self.width, self.top + self.height, col
            )
        return b

    def vs(self, colors: Sequence[str], *ratios: float) -> list[float]:
        """Draws vertical stripes, hoist to fly; returns their boundaries."""
        b = stripes(self.left, self.width, ratios or [1.0] * len(colors))
        for i, col in enumerate(colors):
            self.rect_px(
                b[i], self.top, self.left + self.width, self.top + self.height, col
            )
        return b

    def field(self, col: str) -> None:
        self.rect_px(
            self.left, self.top, self.left + self.width, self.top + self.height, col
        )

    def rect_px(self, x0: float, y0: float, x1: float, y1: float, col: str) -> None:
        self.major.add(col)
        self.add(
            f'<path fill="{col}" d="M{num(x0)} {num(y0)}H{num(x1)}V{num(y1)}H{num(x0)}Z"/>'
        )

    def rect(self, u0: float, v0: float, u1: float, v1: float, col: str) -> None:
        """Draws a rectangle with its edges snapped to whole pixels."""
        x0 = snap_in(self.left, self.width, self.x(u0))
        x1 = snap_in(self.left, self.width, self.x(u1))
        y0 = snap_in(self.top, self.height, self.y(v0))
        y1 = snap_in(self.top, self.height, self.y(v1))
        if x1 <= x0 or y1 <= y0:
            x0, y0, x1, y1 = self.x(u0), self.y(v0), self.x(u1), self.y(v1)
        self.rect_px(x0, y0, x1, y1, col)

    def cross(
        self,
        clip: Box,
        cx: float,
        cy: float,
        w: float,
        col: str,
        wi: float,
        inner_col: str,
    ) -> None:
        """Draws a cross through (cx, cy) in pixels across the box, with arms
        of width w and, if inner_col is set, a narrower cross of width wi
        inside it. The inner cross is at least 1 px wide and its border a
        whole pixel or more, so that both stay crisp even on a small canton."""
        ow = snap_width(cy, w)
        iw = 0.0
        if inner_col:
            iw = max(1.0, round_half_away(wi))
            ow = iw + 2 * max(1.0, round_half_away((w - wi) / 2))
        ay0, ay1 = place(cy, ow)
        ax0, ax1 = place(cx, ow)
        self.rect_px(ax0, clip.y0, ax1, clip.y1, col)
        self.rect_px(clip.x0, ay0, clip.x1, ay1, col)
        if not inner_col:
            return
        ix0, ix1 = place((ax0 + ax1) / 2, iw)
        iy0, iy1 = place((ay0 + ay1) / 2, iw)
        self.rect_px(ix0, clip.y0, ix1, clip.y1, inner_col)
        self.rect_px(clip.x0, iy0, clip.x1, iy1, inner_col)

    def nordic(
        self, x_h: float, w_h: float, col: str, inner_w_h: float, inner_col: str
    ) -> None:
        """Draws a Nordic cross whose vertical arm is centered x_h flag
        heights from the hoist, with arm width w_h, and an optional inner
        cross."""
        h = self.height
        self.cross(
            self.flag_box(),
            self.left + x_h * h,
            self.top + h / 2,
            w_h * h,
            col,
            inner_w_h * h,
            inner_col,
        )

    def poly(self, col: str, *uv: float) -> None:
        """Draws a polygon given as u, v pairs, cut to the flag."""
        pts = [(self.x(uv[i]), self.y(uv[i + 1])) for i in range(0, len(uv) - 1, 2)]
        self.poly_px(col, self.flag_box(), pts)

    def poly_px(self, col: str, clip: Box, pts: list[Point]) -> None:
        self.major.add(col)
        pts = clip_polygon(pts, clip)
        if len(pts) < 3:
            return
        d = "".join(
            ("M" if i == 0 else "L") + f"{num(x)} {num(y)}"
            for i, (x, y) in enumerate(pts)
        )
        self.add(f'<path fill="{col}" d="{d}Z"/>')

    def disc(self, u: float, v: float, r_h: float, col: str) -> None:
        self.major.add(col)
        self.add(
            f'<circle fill="{col}" cx="{num(self.x(u))}" cy="{num(self.y(v))}" '
            f'r="{num(r_h * self.height)}"/>'
        )

    def star_px(
        self, n: int, inner: float, cx: float, cy: float, r: float, rot: float, col: str
    ) -> None:
        """Draws a star with n points at (cx, cy) in pixels, outer radius r,
        inner radius r*inner, its first point rot degrees clockwise from
        straight up."""
        pts: list[Point] = []
        for k in range(2 * n):
            a = (rot + k * 180 / n) * math.pi / 180
            rad = r * inner if k % 2 == 1 else r
            pts.append((cx + rad * math.sin(a), cy - rad * math.cos(a)))
        self.poly_px(col, self.flag_box(), pts)

    def star(self, u: float, v: float, r_h: float, rot: float, col: str) -> None:
        """Draws a five-pointed star at (u, v) with radius r_h flag heights."""
        self.star_px(5, PENTAGRAM, self.x(u), self.y(v), r_h * self.height, rot, col)

    def slant(self, v0: float, v1: float, dv: float, col: str) -> None:
        """Draws a band between the lines through (0, v0-+dv) and (1, v1-+dv)."""
        self.poly(col, 0, v0 - dv, 1, v1 - dv, 1, v1 + dv, 0, v0 + dv)

    def union_jack(self, u0: float, v0: float, u1: float, v1: float) -> None:
        """Draws the Union Flag into the box (u0, v0)-(u1, v1)."""
        blue, red, white = "#012169", "#c8102e", "#ffffff"
        x0, y0, x1, y1 = self.x(u0), self.y(v0), self.x(u1), self.y(v1)
        h = y1 - y0
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        whole = Box(x0, y0, x1, y1)
        self.rect_px(x0, y0, x1, y1, blue)
        # Saint Andrew's and Saint Patrick's saltires, 6/30 and 2/30 of the
        # height, the red counterchanged: below the diagonal in the upper
        # hoist quarter.
        sw, rw = 3 / 30 * h, 2 / 30 * h
        self.poly_px(white, whole, band(x0, y0, x1, y1, -sw, sw))
        self.poly_px(white, whole, band(x0, y1, x1, y0, -sw, sw))
        self.poly_px(red, Box(x0, y0, xm, ym), band(x0, y0, x1, y1, 0, rw))
        self.poly_px(red, Box(xm, ym, x1, y1), band(x0, y0, x1, y1, -rw, 0))
        self.poly_px(red, Box(xm, y0, x1, ym), band(x0, y1, x1, y0, -rw, 0))
        self.poly_px(red, Box(x0, ym, xm, y1), band(x0, y1, x1, y0, 0, rw))
        # Saint George's cross, 6/30 of the height, with its 2/30 white border.
        self.cross(whole, xm, ym, 10 / 30 * h, white, 6 / 30 * h, red)

    def tw_nodes(self, sels: Sequence[Sel]) -> list[Node]:
        src = twemoji.elements(self.code)
        out: list[Node] = []
        for s in sels:
            if s.i >= len(src):
                raise ValueError(f"{self.code}: Twemoji has no element {s.i}")
            n = src[s.i].copy()
            if not n.attrs.get("fill"):
                n.attrs["fill"] = "#000000"
            if s.start > 0:
                parts = subpaths(parse_path(n.attrs.get("d", "")))[s.start :]
                n.attrs["d"] = format_path([seg for part in parts for seg in part])
            out.append(n)
        return out

    def add_nodes(
        self, nodes: list[Node], sx: float, sy: float, dx: float, dy: float
    ) -> None:
        self.add(
            f'<g transform="matrix({num4(sx)} 0 0 {num4(sy)} {num(dx)} {num(dy)})">'
            + "".join(write_node(n) for n in nodes)
            + "</g>"
        )

    def stretch(self, sels: Sequence[Sel]) -> None:
        """Places Twemoji elements where they are on the Twemoji flag (36x26
        at y 5), stretched to this flag's proportions."""
        h = self.height
        self.add_nodes(
            self.tw_nodes(sels),
            self.width / 36,
            h / 26,
            self.left,
            self.top - 5 * h / 26,
        )

    def fit(self, sels: Sequence[Sel]) -> None:
        """Places Twemoji elements at their size relative to the flag's
        height, unstretched, centered where they are centered on the Twemoji
        flag."""
        nodes = self.tw_nodes(sels)
        b = empty_box()
        for n in nodes:
            b.union(node_box(n))
        s = self.height / 26
        tx = self.left + b.cx() / 36 * self.width
        ty = self.top + (b.cy() - 5) / 26 * self.height
        self.add_nodes(nodes, s, s, tx - s * b.cx(), ty - s * b.cy())

    def into(self, sels: Sequence[Sel], src: Box, dst: Box) -> None:
        """Places Twemoji elements so that the box src (in Twemoji
        coordinates) fills the box dst (in pixels)."""
        sx = (dst.x1 - dst.x0) / (src.x1 - src.x0)
        sy = (dst.y1 - dst.y0) / (src.y1 - src.y0)
        self.add_nodes(
            self.tw_nodes(sels), sx, sy, dst.x0 - src.x0 * sx, dst.y0 - src.y0 * sy
        )

    def svg(self, radius: float) -> str:
        """The finished icon, its corners rounded to the given radius. The
        rounding is a mask, which Qt renders from Qt 6.7 on; older versions
        ignore it and show square corners."""
        body = "".join(self.body)
        seen: set[str] = set()
        major: list[str] = []
        minor: list[str] = []
        for m in FILL.finditer(body):
            if (col := m[1]) not in seen:
                seen.add(col)
                (major if col in self.major else minor).append(col)
        mapping = map_colors(sorted(major), sorted(minor), self.pins)
        body = FILL.sub(lambda m: f'fill="{mapping[m[1]]}"', body)

        left, top, width, height = self.left, self.top, self.width, self.height
        shape = rect_path(left, top, width, height, 0)
        bx0, bx1 = left, left + width
        if self.outline:
            # A flag that is not a rectangle keeps its own corners.
            shape, bx0, bx1, radius = self.outline, self.bottom_x0, self.bottom_x1, 0
        s = self.size
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 {s} {s}">'
        ]
        out.append(
            f'<defs><linearGradient id="light" x1="0" y1="{num(top)}" x2="0" '
            f'y2="{num(top + height)}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="#ffffff" stop-opacity="{num(LIGHT_TOP)}"/>'
            '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
        )
        if radius > 0:
            out.append(
                f'<mask id="round" maskUnits="userSpaceOnUse" x="0" y="0" width="{s}" '
                f'height="{s}"><path fill="#ffffff" '
                f'd="{rect_path(left, top, width, height, radius)}"/></mask>'
            )
        out.append("</defs>")
        if radius > 0:
            out.append('<g mask="url(#round)">')
        out.append(body)
        out.append(f'<path fill="url(#light)" d="{shape}"/>')
        if radius > 0:
            # The edges follow the rounded corners: the flag minus itself
            # moved down or up by a pixel, cut to the flag by the mask.
            out.append(
                f'<path fill="#ffffff" fill-opacity="{num(HIGHLIGHT_TOP)}" fill-rule="evenodd" '
                f'd="{shape}{rect_path(left, top + 1, width, height, radius)}"/>'
            )
            out.append(
                f'<path fill="#000000" fill-opacity="{num(SHADOW_BOTTOM)}" fill-rule="evenodd" '
                f'd="{shape}{rect_path(left, top - 1, width, height, radius)}"/>'
            )
            out.append("</g>")
        else:
            if not self.outline:
                out.append(
                    f'<path fill="#ffffff" fill-opacity="{num(HIGHLIGHT_TOP)}" '
                    f'd="{rect_path(left, top, width, 1, 0)}"/>'
                )
            out.append(
                f'<path fill="#000000" fill-opacity="{num(SHADOW_BOTTOM)}" '
                f'd="{rect_path(bx0, top + height - 1, bx1 - bx0, 1, 0)}"/>'
            )
        out.append("</svg>\n")
        return "".join(out)
