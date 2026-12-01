#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Downloads the flag sets into package/contents/flags/<set>/, renaming files to
# region codes (us, de) and gzip-compressing them to .svgz, which Qt reads
# directly. Only flags of countries that have an XKB layout are kept, since the
# widget cannot show any other (see layoutmap.js). Each set gets a LICENSE file
# with credits.
#
# Usage: tools/fetch-flags.sh [set...]   (twemoji, circle-flags, flag-icons; default: all)
# XKB_RULES overrides the layout list (default: /usr/share/X11/xkb/rules/evdev.lst).

set -euo pipefail

TWEMOJI=17.0.3
CIRCLE_FLAGS=2.8.0
FLAG_ICONS=7.6.0

FLAGS="$(cd "$(dirname "$0")/.." && pwd)/package/contents/flags"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# Two-letter XKB layout names, i.e. the region codes the widget can show
LAYOUTS=" $(awk '/^! layout/ { f = 1; next } /^!/ { f = 0 } f && $1 ~ /^[a-z][a-z]$/ { printf "%s ", $1 }' \
    "${XKB_RULES:-/usr/share/X11/xkb/rules/evdev.lst}")"
[[ "$LAYOUTS" == *" us "* ]] || { echo "No XKB layouts found" >&2; exit 1; }

# license <upstream license file> <credit lines...>
license() {
    local file="$1"
    shift
    { printf '%s\n' "$@" "" "-----" ""; cat "$file"; } > "$DEST/LICENSE"
}

github_tarball() { # <owner/repo> <tag> <tar patterns...>
    local repo="$1" tag="$2"
    shift 2
    rm -rf "$WORK/src" && mkdir "$WORK/src"
    curl -fsSL "https://github.com/$repo/archive/refs/tags/$tag.tar.gz" |
        tar -xz -C "$WORK/src" --strip-components=1 --wildcards "$@"
}

twemoji() {
    github_tarball jdecked/twemoji "v$TWEMOJI" '*/LICENSE-GRAPHICS' '*/assets/svg/1f1*'
    # Files are named by code points; regional indicators 1f1e6-1f1ff stand for a-z,
    # e.g. 1f1fa-1f1f8.svg -> us.svg
    local f cp code
    for f in "$WORK"/src/assets/svg/1f1[ef]?-1f1[ef]?.svg; do
        code=""
        for cp in $(basename "$f" .svg | tr - ' '); do
            code+="$(printf "\\x$(printf %x $((0x$cp - 0x1f1e6 + 0x61)))")"
        done
        [[ "$LAYOUTS" == *" $code "* ]] && cp "$f" "$DEST/$code.svg"
    done
    license "$WORK/src/LICENSE-GRAPHICS" \
        "Twemoji $TWEMOJI, https://github.com/jdecked/twemoji" \
        "Copyright 2019 Twitter, Inc and other contributors" \
        "Copyright 2024 jdecked and other contributors" \
        "Licensed under CC-BY 4.0. Files renamed to region codes and gzipped, graphics unmodified."
}

circle-flags() {
    github_tarball HatScripts/circle-flags "v$CIRCLE_FLAGS" '*/LICENSE*' '*/flags/*.svg'
    local f
    for f in "$WORK"/src/flags/*.svg; do
        [[ "$LAYOUTS" == *" $(basename "$f" .svg) "* ]] && cp "$f" "$DEST/"
    done
    # Language flags for layouts without a country, see flagsets.js
    cp "$WORK/src/flags/language/ar.svg" "$DEST/lang-ar.svg"
    cp "$WORK/src/flags/language/eo.svg" "$DEST/lang-eo.svg"
    license "$(ls "$WORK"/src/LICENSE* | head -1)" \
        "Circle Flags $CIRCLE_FLAGS, https://github.com/HatScripts/circle-flags" \
        "Copyright (c) 2024 HatScripts" \
        "Licensed under the MIT License. lang-*.svgz are upstream's language/*.svg, gzipped."
}

flag-icons() {
    github_tarball lipis/flag-icons "v$FLAG_ICONS" '*/LICENSE' '*/flags/1x1/*.svg'
    local f
    for f in "$WORK"/src/flags/1x1/*.svg; do
        [[ "$LAYOUTS" == *" $(basename "$f" .svg) "* ]] && cp "$f" "$DEST/"
    done
    license "$WORK/src/LICENSE" \
        "flag-icons $FLAG_ICONS (square 1x1 variant), https://github.com/lipis/flag-icons" \
        "Copyright (c) 2013 Panayiotis Lipiridis" \
        "Licensed under the MIT License. Files gzipped, graphics unmodified."
}

SETS=(twemoji circle-flags flag-icons)

for s in "${@:-${SETS[@]}}"; do
    [[ " ${SETS[*]} " == *" $s "* ]] || { echo "Unknown flag set: $s (known: ${SETS[*]})" >&2; exit 1; }
done

for s in "${@:-${SETS[@]}}"; do
    # Build in the work directory, so a failed download keeps the old set.
    DEST="$WORK/out/$s"
    mkdir -p "$DEST"
    "$s"
    for f in "$DEST"/*.svg; do gzip -9n "$f" && mv "$f.gz" "${f}z"; done
    rm -rf "${FLAGS:?}/$s" && mkdir -p "$FLAGS" && mv "$DEST" "$FLAGS/$s"
    echo "$s: $(ls "$FLAGS/$s"/*.svgz | wc -l) flags, $(du -sh "$FLAGS/$s" | cut -f1)"
done
