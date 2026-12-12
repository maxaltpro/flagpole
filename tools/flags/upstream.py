# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

# These sets come from other projects, at pinned releases. Their files are
# renamed to the flag names of layoutmap.js (us, de), and only the flags the
# widget can show are kept.

from __future__ import annotations

import posixpath
import re
import tarfile
import urllib.request

import generated
from layouts import flag_names

# flags.py picks elements of Twemoji flags by number: check them when
# updating Twemoji.
TWEMOJI = "17.0.3"
CIRCLE_FLAGS = "2.8.0"

# The keys are paths within the set's folder.
Files = dict[str, bytes]


def license_file(credits: list[str], text: str) -> str:
    return "\n".join(credits) + "\n\n-----\n\n" + text


# `wanted` is a regular expression for the paths within the release. A symbolic
# link gets the content of its target.
def github_release(repo: str, tag: str, wanted: str) -> Files:
    url = f"https://github.com/{repo}/archive/refs/tags/{tag}.tar.gz"
    files: Files = {}
    links: dict[str, str] = {}
    with (
        urllib.request.urlopen(url) as response,
        tarfile.open(fileobj=response, mode="r|gz") as tar,
    ):
        for member in tar:
            path = member.name.partition("/")[2]
            if member.isfile():
                files[path] = tar.extractfile(member).read()
            elif member.issym():
                links[path] = posixpath.normpath(
                    posixpath.join(posixpath.dirname(path), member.linkname)
                )
    for path, target in links.items():
        if target in files:
            files[path] = files[target]
    return {path: data for path, data in files.items() if re.fullmatch(wanted, path)}


def twemoji() -> Files:
    src = github_release(
        "jdecked/twemoji",
        f"v{TWEMOJI}",
        r"LICENSE-GRAPHICS|assets/svg/1f1[ef].-1f1[ef].\.svg",
    )
    keep = flag_names()
    files: Files = {}
    for path, data in src.items():
        # Files are named by code points. The regional indicators 1f1e6-1f1ff
        # stand for a-z, so 1f1fa-1f1f8.svg is us.svg.
        if m := re.fullmatch(r"assets/svg/(.+)-(.+)\.svg", path):
            code = "".join(chr(int(cp, 16) - 0x1F1E6 + ord("a")) for cp in m.groups())
            if code in keep:
                files[f"{code}.svg"] = data
    generated_credits = generated.add("twemoji", files, keep)
    credits = [
        f"Twemoji {TWEMOJI}, https://github.com/jdecked/twemoji",
        "Copyright 2019 Twitter, Inc and other contributors",
        "Copyright 2024 jdecked and other contributors",
        "Licensed under CC-BY 4.0. Files renamed to flag names, graphics unmodified.",
        *generated_credits,
    ]
    files["LICENSE"] = license_file(credits, src["LICENSE-GRAPHICS"].decode()).encode()
    return files


def circle_flags() -> Files:
    src = github_release(
        "HatScripts/circle-flags",
        f"v{CIRCLE_FLAGS}",
        r"LICENSE.*|flags/[^/]+\.svg|flags/language/eo\.svg",
    )
    # Esperanto has no country: its flag is upstream's language flag.
    src["flags/epo.svg"] = src.pop("flags/language/eo.svg")
    keep = flag_names()
    files: Files = {}
    for path, data in src.items():
        if (m := re.fullmatch(r"flags/([^/]+)\.svg", path)) and m[1] in keep:
            files[f"{m[1]}.svg"] = data
    generated_credits = generated.add("circle-flags", files, keep)
    credits = [
        f"Circle Flags {CIRCLE_FLAGS}, https://github.com/HatScripts/circle-flags",
        "Copyright (c) 2024 HatScripts",
        "Licensed under the MIT License. epo.svg is upstream's language/eo.svg.",
        *generated_credits,
    ]
    text = src[min(p for p in src if p.startswith("LICENSE"))].decode()
    files["LICENSE"] = license_file(credits, text).encode()
    return files
