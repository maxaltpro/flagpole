# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

"""SVG path data: parsing to absolute segments, formatting and transforming."""

from __future__ import annotations

import math
from dataclasses import dataclass

# One segment of a path in absolute coordinates: a command, one of M, L, C,
# Q, A or Z (H, V, S and T are converted to L, C and Q), and its arguments.
Segment = tuple[str, list[float]]

COMMANDS = "MmLlHhVvCcSsQqTtAaZz"
SEPARATORS = " \t\r\n,"


def is_digit(ch: str) -> bool:
    return "0" <= ch <= "9"


class _Scanner:
    def __init__(self, s: str) -> None:
        self.s = s
        self.i = 0

    def more(self) -> bool:
        self.skip_separators()
        return self.i < len(self.s)

    def skip_separators(self) -> None:
        while self.i < len(self.s) and self.s[self.i] in SEPARATORS:
            self.i += 1

    def number(self) -> float:
        self.skip_separators()
        s, start = self.s, self.i
        if self.i < len(s) and s[self.i] in "+-":
            self.i += 1
        dot = False
        while self.i < len(s):
            if is_digit(s[self.i]):
                self.i += 1
            elif s[self.i] == "." and not dot:
                dot = True
                self.i += 1
            else:
                break
        if self.i < len(s) and s[self.i] in "eE":
            j = self.i + 1
            if j < len(s) and s[j] in "+-":
                j += 1
            if j < len(s) and is_digit(s[j]):
                self.i = j
                while self.i < len(s) and is_digit(s[self.i]):
                    self.i += 1
        try:
            return float(s[start : self.i])
        except ValueError:
            raise ValueError(f"bad number at {start} in path {s!r}") from None

    def flag(self) -> float:
        """Reads an arc flag, which may be written without a separator
        ("a1 1 0 01 1 1")."""
        self.skip_separators()
        if self.i < len(self.s) and self.s[self.i] in "01":
            self.i += 1
            return float(self.s[self.i - 1])
        raise ValueError(f"bad arc flag at {self.i} in path {self.s!r}")


def parse_path(d: str) -> list[Segment]:
    """Converts SVG path data to absolute segments."""
    p = _Scanner(d)
    segs: list[Segment] = []
    cx = cy = sx = sy = 0.0  # current point, subpath start
    qx = qy = 0.0  # last control point, for S and T
    cmd = last = ""
    while p.more():
        ch = d[p.i]
        if ch in COMMANDS:
            cmd = ch
            p.i += 1
        elif cmd in ("", "Z", "z"):
            raise ValueError(f"unexpected {ch!r} at {p.i} in path {d!r}")
        rel = cmd.islower()
        ox, oy = (cx, cy) if rel else (0.0, 0.0)
        match cmd.upper():
            case "M":
                cx, cy = ox + p.number(), oy + p.number()
                sx, sy = cx, cy
                segs.append(("M", [cx, cy]))
                # Further coordinate pairs are implicit line-tos.
                cmd = "l" if rel else "L"
            case "L":
                cx, cy = ox + p.number(), oy + p.number()
                segs.append(("L", [cx, cy]))
            case "H":
                cx = ox + p.number()
                segs.append(("L", [cx, cy]))
            case "V":
                cy = oy + p.number()
                segs.append(("L", [cx, cy]))
            case "C":
                x1, y1 = ox + p.number(), oy + p.number()
                x2, y2 = ox + p.number(), oy + p.number()
                cx, cy = ox + p.number(), oy + p.number()
                qx, qy = x2, y2
                segs.append(("C", [x1, y1, x2, y2, cx, cy]))
            case "S":
                x1, y1 = (2 * cx - qx, 2 * cy - qy) if last == "C" else (cx, cy)
                x2, y2 = ox + p.number(), oy + p.number()
                cx, cy = ox + p.number(), oy + p.number()
                qx, qy = x2, y2
                segs.append(("C", [x1, y1, x2, y2, cx, cy]))
            case "Q":
                qx, qy = ox + p.number(), oy + p.number()
                cx, cy = ox + p.number(), oy + p.number()
                segs.append(("Q", [qx, qy, cx, cy]))
            case "T":
                qx, qy = (2 * cx - qx, 2 * cy - qy) if last == "Q" else (cx, cy)
                cx, cy = ox + p.number(), oy + p.number()
                segs.append(("Q", [qx, qy, cx, cy]))
            case "A":
                rx, ry, rot = p.number(), p.number(), p.number()
                large, sweep = p.flag(), p.flag()
                cx, cy = ox + p.number(), oy + p.number()
                segs.append(("A", [rx, ry, rot, large, sweep, cx, cy]))
            case "Z":
                cx, cy = sx, sy
                segs.append(("Z", []))
        last = segs[-1][0]
    return segs


def subpaths(segs: list[Segment]) -> list[list[Segment]]:
    """Splits segments at each move-to."""
    out: list[list[Segment]] = []
    for seg in segs:
        if seg[0] == "M" or not out:
            out.append([])
        out[-1].append(seg)
    return out


def format_path(segs: list[Segment]) -> str:
    return "".join(cmd + " ".join(num(a) for a in args) for cmd, args in segs)


def transform_path(
    segs: list[Segment], sx: float, sy: float, dx: float, dy: float
) -> list[Segment]:
    """Scales path segments by (sx, sy), then moves them by (dx, dy)."""
    out: list[Segment] = []
    for cmd, args in segs:
        a = list(args)
        if cmd == "A":
            a[0], a[1] = a[0] * sx, a[1] * sy
            a[5], a[6] = a[5] * sx + dx, a[6] * sy + dy
        else:
            for j in range(0, len(a) - 1, 2):
                a[j], a[j + 1] = a[j] * sx + dx, a[j + 1] * sy + dy
        out.append((cmd, a))
    return out


@dataclass
class Box:
    """An axis-aligned bounding box."""

    x0: float
    y0: float
    x1: float
    y1: float

    def add(self, x: float, y: float) -> None:
        self.x0, self.y0 = min(self.x0, x), min(self.y0, y)
        self.x1, self.y1 = max(self.x1, x), max(self.y1, y)

    def union(self, o: Box) -> None:
        if o.x0 <= o.x1:
            self.add(o.x0, o.y0)
            self.add(o.x1, o.y1)

    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    def cy(self) -> float:
        return (self.y0 + self.y1) / 2


def empty_box() -> Box:
    return Box(math.inf, math.inf, -math.inf, -math.inf)


def path_box(segs: list[Segment]) -> Box:
    """Bounds the segments' end and control points, a close enough bound for
    placing emblems."""
    b = empty_box()
    for cmd, args in segs:
        if cmd == "A":
            b.add(args[5], args[6])
        else:
            for i in range(0, len(args) - 1, 2):
                b.add(args[i], args[i + 1])
    return b


def round_half_away(x: float) -> float:
    """Rounds half away from zero; Python's round() rounds half to even."""
    t = math.trunc(x)
    if abs(x - t) >= 0.5:
        t += 1 if x > 0 else -1
    return float(t)


def num(v: float) -> str:
    """Formats a coordinate compactly, with at most three decimals."""
    v = round_half_away(v * 1000) / 1000
    if v == 0:
        return "0"
    s = repr(v)
    return s.removesuffix(".0")
