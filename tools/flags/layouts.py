# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

LAYOUTMAP = (
    Path(__file__).resolve().parents[2]
    / "package"
    / "contents"
    / "code"
    / "layoutmap.js"
)


# Each set needs a flag for every XKB layout named after its country, and those
# that layoutmap.js gives the other layouts. Plasma offers the exotic layouts
# too, so they come from both XKB rules files. XKB_RULES overrides the folder
# they are read from.
def flag_names() -> set[str]:
    rules = Path(os.environ.get("XKB_RULES", "/usr/share/X11/xkb/rules"))
    names: set[str] = set()
    for file in ("evdev.xml", "evdev.extras.xml"):
        for item in (
            ET.parse(rules / file).getroot().iterfind("layoutList/layout/configItem")
        ):
            if re.fullmatch(r"[a-z]{2}", name := item.findtext("name", "")):
                names.add(name)
    if "us" not in names:
        raise ValueError(f"no XKB layouts found in {rules}")
    exceptions = re.search(
        r"const exceptions = \{(.*?)\};", LAYOUTMAP.read_text(), re.DOTALL
    )
    if not exceptions:
        raise ValueError(f"no exceptions in {LAYOUTMAP}")
    names.update(re.findall(r'"[^"]+":\s*"([^"]+)"', exceptions[1]))
    return names
