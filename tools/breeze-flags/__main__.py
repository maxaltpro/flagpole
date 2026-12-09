# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Draws Flagpole's Breeze flag sets: flags in the style of the stock Breeze
icon theme, in its fixed icon sizes, written to
package/contents/flags/breeze/<size>/<region code>.svgz, and the same with
rounded corners to package/contents/flags/breeze-rounded.

Plain flags are drawn here, on the pixel grid of each size. Emblems too
detailed to draw here come from the Twemoji set in package/contents/flags/
twemoji (fetched by tools/fetch-flags.sh). Colors move to the Breeze palette.

Usage, from the repository root:

    python3 tools/breeze-flags              regenerate the sets
    python3 tools/breeze-flags --svg DIR    write plain SVG files to DIR instead
    python3 tools/breeze-flags --dump CODE  list a Twemoji flag's elements
"""

from __future__ import annotations

import argparse
import gzip
import shutil
import sys
from pathlib import Path

import twemoji
from canvas import FLAG_SIZES, Canvas
from flags import SPECS
from svgfile import node_box
from svgpath import parse_path, subpaths

# The icon sizes generated; Flagpole picks the closest one.
SIZES = (16, 22, 32)

# The flag sets generated: the same flags, square or rounded. The corner
# radius is a fraction of the width of a rectangular flag at each size, so that
# square flags are rounded alike.
SETS = (
    ("breeze", 0.0),
    ("breeze-rounded", 4 / 36),  # as on Twemoji flags: a radius of 4 on a flag 36 wide
)


def license_file(ccby: str) -> str:
    return (
        "Breeze flags, drawn for Flagpole by tools/breeze-flags\n"
        "Copyright 2026 Maxim Altoukhov\n"
        f"Emblems adapted from Twemoji {twemoji.VERSION}, https://github.com/jdecked/twemoji\n"
        "Copyright 2019 Twitter, Inc and other contributors\n"
        "Copyright 2024 jdecked and other contributors\n"
        "Licensed under CC-BY 4.0. Twemoji emblems are rescaled and recolored to the "
        "Breeze palette.\n"
        "\n-----\n\n" + ccby
    )


def write_file(path: Path, text: str, compress: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = text.encode()
    if compress:
        data = gzip.compress(data, compresslevel=9, mtime=0)
    path.write_bytes(data)


def dump(code: str) -> None:
    """Lists a Twemoji flag's top-level elements, for writing flags.py."""
    for i, n in enumerate(twemoji.elements(code)):
        b = node_box(n)
        info = ""
        if n.name == "path":
            info = f" subpaths={len(subpaths(parse_path(n.attrs.get('d', ''))))}"
        fill = n.attrs.get("fill", "")
        print(
            f"{i:2d} {n.name:<7} fill={fill:<8} "
            f"box={b.x0:5.1f},{b.y0:5.1f}-{b.x1:5.1f},{b.y1:5.1f}{info}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="breeze-flags",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="repository root (default: the one this tool is in)",
    )
    parser.add_argument(
        "--svg", type=Path, metavar="DIR", help="write plain SVG files to DIR instead"
    )
    parser.add_argument(
        "--only",
        metavar="CODES",
        help="comma-separated region codes to draw (default: all)",
    )
    parser.add_argument(
        "--dump", metavar="CODE", help="list a Twemoji flag's elements and exit"
    )
    args = parser.parse_args()

    flags = args.root / "package" / "contents" / "flags"
    twemoji.directory = flags / "twemoji"
    if args.dump:
        dump(args.dump)
        return
    try:
        credit = twemoji.license_text()
    except (OSError, ValueError) as e:
        sys.exit(str(e))

    only = args.only.split(",") if args.only else None
    codes = sorted(code for code in SPECS if only is None or code in only)
    missing = 0
    for f in sorted(twemoji.directory.glob("*.svgz")):
        if f.stem not in SPECS:
            print(f"no Breeze flag for {f.stem}", file=sys.stderr)
            missing += 1

    def dest(set_id: str) -> Path:
        return args.svg / set_id if args.svg else flags / f"{set_id}.new"

    if not args.svg:
        for set_id, _ in SETS:
            shutil.rmtree(dest(set_id), ignore_errors=True)
    for code in codes:
        spec = SPECS[code]
        for size in SIZES:
            c = Canvas(code, size, spec.square)
            spec.draw(c)
            for set_id, radius in SETS:
                svg = c.svg(radius * FLAG_SIZES[size][0])
                file = dest(set_id) / str(size) / code
                if args.svg:
                    write_file(file.with_suffix(".svg"), svg, False)
                else:
                    write_file(file.with_suffix(".svgz"), svg, True)
    if args.svg:
        return
    for set_id, _ in SETS:
        write_file(dest(set_id) / "LICENSE", license_file(credit), False)
    if only is not None or missing:
        sys.exit(f"partial sets left in {dest('*')}")
    for set_id, _ in SETS:
        out = flags / set_id
        shutil.rmtree(out, ignore_errors=True)
        dest(set_id).rename(out)
        print(f"{set_id}: {len(codes)} flags in {len(SIZES)} sizes")


if __name__ == "__main__":
    main()
