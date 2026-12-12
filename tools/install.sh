#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

# An installed copy is updated in place, because `kpackagetool6 --upgrade`
# removes the package before reinstalling it: the system tray then drops the
# Flagpole instance and creates a new one, losing its settings. plasmashell is
# restarted because it keeps the old QML and JavaScript cached, while the
# settings dialog loads the new files, so the two would disagree.

set -euo pipefail

PACKAGE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/package"
ID="$(sed -n 's/^ *"Id": *"\([^"]*\)".*/\1/p' "$PACKAGE/metadata.json")"
TARGET="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/plasmoids/$ID"

if [[ -d "$TARGET" ]]; then
    cp -a "$PACKAGE/." "$TARGET/"
    (cd "$TARGET" && find . -type f) | while read -r f; do
        [[ -e "$PACKAGE/$f" ]] || rm -f "$TARGET/$f"
    done
    find "$TARGET" -type d -empty -delete
    echo "Updated $TARGET"
else
    kpackagetool6 -t Plasma/Applet -i "$PACKAGE"
fi

if systemctl --user --quiet is-active plasma-plasmashell; then
    systemctl --user restart plasma-plasmashell
    echo "Restarted plasmashell"
else
    echo "Log out and back in to load the new version."
fi
