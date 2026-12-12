# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

# This updates the translations in po/, package/contents/locale/ and metadata.json,
# as AGENTS.md describes. It needs Python 3.11 or later and GNU gettext
# (xgettext, msgmerge, msgfmt).

from __future__ import annotations

import gettext
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "package"
PO = ROOT / "po"
METADATA = PACKAGE / "metadata.json"

HEADER = """\
# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later
"""

KDE_KEYWORDS = ["i18n:1", "i18nc:1c,2", "i18np:1,2", "i18ncp:1c,2,3"]


def po_string(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


# Each string comes as (key, context, text), where the key is the path to it,
# such as "KPlugin/Description".
def metadata_strings(metadata: dict) -> list[tuple[str, str, str]]:
    plugin = metadata["KPlugin"]
    strings = [
        (
            "KPlugin/Description",
            "@info the widget's description, as in the widget explorer",
            plugin["Description"],
        )
    ]
    for i, author in enumerate(plugin.get("Authors", [])):
        if "Task" in author:
            strings.append(
                (f"KPlugin/Authors/{i}/Task", "@info:credit", author["Task"])
            )
    return strings


def template(metadata: dict, bugs: str) -> str:
    sources = sorted(
        str(p.relative_to(ROOT))
        for p in (PACKAGE / "contents").rglob("*")
        if p.suffix in (".qml", ".js")
    )
    pot = subprocess.run(
        ["xgettext", "--from-code=UTF-8", "--language=C++", "--kde"]
        + ["--no-wrap", "--add-location=file"]
        + [f"--keyword={k}" for k in KDE_KEYWORDS]
        + ["--package-name=Flagpole", f"--msgid-bugs-address={bugs}", "--output=-"]
        + sources,
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    # Replace xgettext's placeholder comments with the file's SPDX lines.
    pot = HEADER + pot[pot.index('msgid ""') :]
    for _, context, text in metadata_strings(metadata):
        pot += (
            f"\n#: {METADATA.relative_to(ROOT)}\n"
            f"msgctxt {po_string(context)}\n"
            f"msgid {po_string(text)}\n"
            'msgstr ""\n'
        )
    return pot


# A template that would differ only in its creation date is left alone, so that
# the catalogs keep their dates too.
def write_template(path: Path, pot: str) -> None:
    undated = re.compile(r'^"POT-Creation-Date: .*\n', re.MULTILINE)
    if path.exists() and undated.sub("", path.read_text()) == undated.sub("", pot):
        return
    path.write_text(pot)


# The translations of a string follow it, as Name[de] for Name, in place of the
# previous ones.
def set_translations(metadata: dict, translations: dict[str, dict[str, str]]) -> None:
    def rebuild(obj: dict, prefix: str) -> dict:
        out: dict = {}
        for key, value in obj.items():
            if re.fullmatch(r".+\[.+\]", key):
                continue
            if isinstance(value, dict):
                value = rebuild(value, f"{prefix}{key}/")
            elif isinstance(value, list):
                value = [
                    rebuild(v, f"{prefix}{key}/{i}/") if isinstance(v, dict) else v
                    for i, v in enumerate(value)
                ]
            out[key] = value
            for lang, text in sorted(translations.get(prefix + key, {}).items()):
                out[f"{key}[{lang}]"] = text
        return out

    rebuilt = rebuild(metadata, "")
    metadata.clear()
    metadata.update(rebuilt)


def main() -> None:
    metadata = json.loads(METADATA.read_text())
    domain = "plasma_applet_" + metadata["KPlugin"]["Id"]
    bugs = metadata["KPlugin"]["BugReportUrl"]
    pot_path = PO / f"{domain}.pot"
    PO.mkdir(exist_ok=True)
    write_template(pot_path, template(metadata, bugs))

    locale = PACKAGE / "contents" / "locale"
    shutil.rmtree(locale, ignore_errors=True)
    strings = metadata_strings(metadata)
    translations: dict[str, dict[str, str]] = {key: {} for key, _, _ in strings}
    gaps = False
    for po in sorted(PO.glob("*.po")):
        lang = po.stem
        subprocess.run(
            [
                "msgmerge",
                "--quiet",
                "--update",
                "--backup=none",
                "--previous",
                "--no-wrap",
            ]
            + [str(po), str(pot_path)],
            check=True,
        )
        mo = locale / lang / "LC_MESSAGES" / f"{domain}.mo"
        mo.parent.mkdir(parents=True)
        result = subprocess.run(
            ["msgfmt", "--check", "--statistics", f"--output-file={mo}", str(po)],
            check=True,
            capture_output=True,
            text=True,
        )
        # The statistics come after any warnings, and name untranslated and fuzzy
        # strings only if there are any.
        *warnings, stats = result.stderr.strip().splitlines()
        if warnings or "untranslated" in stats or "fuzzy" in stats:
            gaps = True
            print("\n".join([*warnings, f"{lang}: {stats}"]))
        with mo.open("rb") as f:
            catalog = gettext.GNUTranslations(f)
        for key, context, text in strings:
            if (translated := catalog.pgettext(context, text)) != text:
                translations[key][lang] = translated

    set_translations(metadata, translations)
    METADATA.write_text(json.dumps(metadata, indent=4, ensure_ascii=False) + "\n")
    print(f"{len(list(PO.glob('*.po')))} languages")
    if gaps:
        sys.exit("some catalogs have gaps or problems")


if __name__ == "__main__":
    main()
