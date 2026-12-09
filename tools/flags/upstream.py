# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The flag sets that come from other projects, at pinned releases. Files are
renamed to region codes (us, de), and only the flags of countries that have an
XKB layout are kept, since the widget cannot show any other (see
layoutmap.js)."""

from __future__ import annotations

import os
import re
import tarfile
import urllib.request
from pathlib import Path

# flags.py picks elements of Twemoji flags by number: check them when
# updating Twemoji.
TWEMOJI = "17.0.3"
CIRCLE_FLAGS = "2.8.0"

# A set's files, by path within its folder.
Files = dict[str, bytes]


def license_file(credits: list[str], text: str) -> str:
    """A set's LICENSE: its credits, then the license text."""
    return "\n".join(credits) + "\n\n-----\n\n" + text


def regions() -> set[str]:
    """The two-letter XKB layout names, i.e. the region codes the widget can
    show. XKB_RULES overrides the rules file they are read from."""
    rules = Path(os.environ.get("XKB_RULES", "/usr/share/X11/xkb/rules/evdev.lst"))
    names: set[str] = set()
    in_layouts = False
    for line in rules.read_text().splitlines():
        if line.startswith("!"):
            in_layouts = line.split() == ["!", "layout"]
        elif in_layouts and (m := re.match(r"\s*([a-z]{2})\s", line)):
            names.add(m[1])
    if "us" not in names:
        raise ValueError(f"no XKB layouts found in {rules}")
    return names


def github_release(repo: str, tag: str, wanted: str) -> Files:
    """The files of a GitHub release whose paths, within the release, match
    the regular expression `wanted`."""
    url = f"https://github.com/{repo}/archive/refs/tags/{tag}.tar.gz"
    files: Files = {}
    with (
        urllib.request.urlopen(url) as response,
        tarfile.open(fileobj=response, mode="r|gz") as tar,
    ):
        for member in tar:
            path = member.name.partition("/")[2]
            if member.isfile() and re.fullmatch(wanted, path):
                files[path] = tar.extractfile(member).read()
    return files


def twemoji() -> Files:
    src = github_release(
        "jdecked/twemoji",
        f"v{TWEMOJI}",
        r"LICENSE-GRAPHICS|assets/svg/1f1[ef].-1f1[ef].\.svg",
    )
    keep = regions()
    files: Files = {}
    for path, data in src.items():
        # Files are named by code points; the regional indicators 1f1e6-1f1ff
        # stand for a-z, e.g. 1f1fa-1f1f8.svg -> us.svg
        if m := re.fullmatch(r"assets/svg/(.+)-(.+)\.svg", path):
            code = "".join(chr(int(cp, 16) - 0x1F1E6 + ord("a")) for cp in m.groups())
            if code in keep:
                files[f"{code}.svg"] = data
    credits = [
        f"Twemoji {TWEMOJI}, https://github.com/jdecked/twemoji",
        "Copyright 2019 Twitter, Inc and other contributors",
        "Copyright 2024 jdecked and other contributors",
        "Licensed under CC-BY 4.0. Files renamed to region codes, graphics unmodified.",
    ]
    files["LICENSE"] = license_file(credits, src["LICENSE-GRAPHICS"].decode()).encode()
    return files


def circle_flags() -> Files:
    src = github_release(
        "HatScripts/circle-flags",
        f"v{CIRCLE_FLAGS}",
        r"LICENSE.*|flags/[^/]+\.svg|flags/language/(ar|eo)\.svg",
    )
    keep = regions()
    files: Files = {}
    for path, data in src.items():
        if (m := re.fullmatch(r"flags/([^/]+)\.svg", path)) and m[1] in keep:
            files[f"{m[1]}.svg"] = data
    # Language flags for layouts without a country, see flagsets.js
    files["lang-ar.svg"] = src["flags/language/ar.svg"]
    files["lang-eo.svg"] = src["flags/language/eo.svg"]
    credits = [
        f"Circle Flags {CIRCLE_FLAGS}, https://github.com/HatScripts/circle-flags",
        "Copyright (c) 2024 HatScripts",
        "Licensed under the MIT License. lang-*.svg are upstream's language/*.svg.",
    ]
    text = src[min(p for p in src if p.startswith("LICENSE"))].decode()
    files["LICENSE"] = license_file(credits, text).encode()
    return files
