#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

ruff format --check tools
ruff check tools
shellcheck -S warning tools/*.sh

for po in po/*.po; do
    msgfmt --check --output-file=/dev/null "$po"
done

# Distributions keep qmllint in Qt's own bin folder.
qmllint="$(command -v /usr/lib64/qt6/bin/qmllint /usr/lib/qt6/bin/qmllint qmllint | head -n 1)"
# Two kinds of warnings are expected: calls of the i18n functions, unqualified
# because Plasma provides them through the QML context, and the settings, which
# Plasma adds to Plasmoid.configuration from config/main.xml at run time.
{ "$qmllint" --json - package/contents/ui/*.qml package/contents/config/*.qml || true; } | python3 -c '
import json, sys

unexpected = 0
for file in json.load(sys.stdin)["files"]:
    lines = open(file["filename"], encoding="utf-8").read().splitlines()
    for w in file["warnings"]:
        start = w.get("column", 1) - 1
        name = lines[w["line"] - 1][start : start + w.get("length", 0)] if "line" in w else ""
        if (
            w["type"] == "info"
            or (w.get("id") == "unqualified" and name.startswith("i18n"))
            or (w.get("id") == "missing-property" and "KConfigPropertyMap" in w["message"])
        ):
            continue
        print("%s:%s: %s: %s" % (file["filename"], w.get("line", 0), w["type"], w["message"]))
        unexpected += 1
sys.exit(1 if unexpected else 0)
' || { echo "qmllint found problems"; exit 1; }

reuse lint --quiet
echo "All checks passed"
