# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

# The Twemoji set in the package is the source of the emblems too detailed to
# draw in the Breeze sets.

from __future__ import annotations

import functools
from pathlib import Path

from svgfile import Node, read_svg
from upstream import TWEMOJI

# __main__.py sets the set's folder.
directory = Path()


@functools.cache
def elements(code: str) -> list[Node]:
    return read_svg(directory / f"{code}.svg")


# This fails unless the set is the pinned release, since flags.py picks
# elements from it by number.
def license_text() -> str:
    text = (directory / "LICENSE").read_bytes().decode()
    if not text.startswith(f"Twemoji {TWEMOJI},"):
        raise ValueError(f"the Twemoji set is not release {TWEMOJI}: make it first")
    _, separator, after = text.partition("\n-----\n")
    if not separator:
        raise ValueError("no license text in the Twemoji set's LICENSE")
    return after.lstrip("\n")
