#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Installs or updates Flagpole for the current user, then restarts plasmashell
# so that it loads the new version.
#
# Why not `kpackagetool6 -u`: it removes the package before reinstalling it, so
# the system tray drops the Flagpole instance and creates a new one, losing its
# settings. And plasmashell keeps the old QML/JS cached until it restarts, while
# the settings dialog loads the new files, so the two disagree.
#
# Usage: tools/install.sh

set -euo pipefail

PACKAGE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/package"
ID="$(sed -n 's/^ *"Id": *"\([^"]*\)".*/\1/p' "$PACKAGE/metadata.json")"
TARGET="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/plasmoids/$ID"

if [[ -d "$TARGET" ]]; then
    # Update in place, so the widget never disappears from plasmashell's view.
    cp -a "$PACKAGE/." "$TARGET/"
    # Remove files that no longer exist in the package.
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
