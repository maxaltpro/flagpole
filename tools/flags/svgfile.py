# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from svgpath import Box, empty_box, format_path, parse_path, path_box


@dataclass
class Node:
    name: str
    attrs: dict[str, str]
    children: list[Node] = field(default_factory=list)

    # The attributes of a copy can be changed, but its children are shared.
    def copy(self) -> Node:
        return Node(self.name, dict(self.attrs), self.children)

    def float_attr(self, name: str) -> float:
        try:
            return float(self.attrs.get(name, ""))
        except ValueError:
            return 0.0


def _local(name: str) -> str:
    return name.rpartition("}")[2]


def _node(e: ET.Element) -> Node:
    attrs = {_local(k): v for k, v in e.attrib.items()}
    return Node(_local(e.tag), attrs, [_node(c) for c in e])


def read_svg(path: Path) -> list[Node]:
    root = ET.fromstring(path.read_bytes())
    if _local(root.tag) != "svg":
        raise ValueError(f"{path}: not an SVG file")
    return [_node(e) for e in root]


# Only the CSS color names that occur in the source files are listed.
NAMED_COLORS = {
    "navy": "#000080",
    "red": "#ff0000",
    "white": "#ffffff",
    "black": "#000000",
}


# The result is a lowercase #rrggbb, or empty for none or a reference.
def norm_color(c: str) -> str:
    c = c.strip().lower()
    if c in NAMED_COLORS:
        return NAMED_COLORS[c]
    if len(c) == 4 and c.startswith("#"):
        return "#" + c[1] * 2 + c[2] * 2 + c[3] * 2
    if len(c) == 7 and c.startswith("#"):
        return c
    return ""


# Attributes that have no effect on how Qt renders the element are left out.
def write_node(n: Node) -> str:
    out = ["<" + n.name]
    for name, value in n.attrs.items():
        if name in ("clip-rule", "id"):
            continue
        if name == "fill":
            value = norm_color(value) or value
        elif name == "d":
            value = format_path(parse_path(value))
        out.append(f' {name}="{value}"')
    if not n.children:
        out.append("/>")
    else:
        out.append(">")
        out.extend(write_node(c) for c in n.children)
        out.append(f"</{n.name}>")
    return "".join(out)


def node_box(n: Node) -> Box:
    match n.name:
        case "path":
            return path_box(parse_path(n.attrs.get("d", "")))
        case "circle":
            cx, cy, r = n.float_attr("cx"), n.float_attr("cy"), n.float_attr("r")
            return Box(cx - r, cy - r, cx + r, cy + r)
        case "ellipse":
            cx, cy = n.float_attr("cx"), n.float_attr("cy")
            rx, ry = n.float_attr("rx"), n.float_attr("ry")
            return Box(cx - rx, cy - ry, cx + rx, cy + ry)
        case "rect":
            x, y = n.float_attr("x"), n.float_attr("y")
            return Box(x, y, x + n.float_attr("width"), y + n.float_attr("height"))
        case "g":
            b = empty_box()
            for c in n.children:
                b.union(node_box(c))
            return b
    raise ValueError(f"unsupported element <{n.name}>")
