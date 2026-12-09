# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Twemoji flag set in package/contents/flags/twemoji, the source of the
emblems too detailed to draw here (fetched by tools/fetch-flags.sh)."""

from __future__ import annotations

import functools
from pathlib import Path

from svgfile import Node, read_svg

# The Twemoji release the element numbers in flags.py refer to.
VERSION = "17.0.3"

# The set's folder; __main__.py sets it from the repository root.
directory = Path()


@functools.cache
def elements(code: str) -> list[Node]:
    """The top-level elements of a Twemoji flag."""
    return read_svg(directory / f"{code}.svgz")


def license_text() -> str:
    """Makes sure the Twemoji set is the release flags.py was written against,
    since it picks Twemoji elements by number, and returns the license text
    that follows its credits."""
    text = (directory / "LICENSE").read_bytes().decode()
    if not text.startswith(f"Twemoji {VERSION},"):
        raise ValueError(
            f"the Twemoji set is not release {VERSION}: check the element numbers "
            "in flags.py, then update twemoji.VERSION"
        )
    _, separator, after = text.partition("\n-----\n")
    if not separator:
        raise ValueError("no license text in the Twemoji set's LICENSE")
    return after.lstrip("\n")
