// SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
// SPDX-License-Identifier: GPL-3.0-or-later

// A flag stands for the country the layout belongs to or comes from, not the
// country of its user.
//
// Nearly all XKB layouts are named after the ISO 3166-1 alpha-2 code of their
// country, so two-letter names map to themselves. Other layouts are listed
// here; tools/flags reads this list too, to know which flags each set needs.
// Layouts without a country of their own (bqn, the ancient scripts, custom)
// map to no flag, and the widget shows their label instead, like the built-in
// Keyboard Layout widget.

.pragma library

const exceptions = {
    "apl": "us",         // IBM created APL.
    "ara": "sa",         // Arabic comes from the Arabian Peninsula.
    "brai": "fr",        // Louis Braille was French.
    "epo": "epo",        // Esperanto has its own flag.
    "latam": "mx",       // Mexico has the most speakers of Spanish.
    "mao": "nz",         // Older xkeyboard-config releases call Maori this.
    "nec_vndr/jp": "jp", // The NEC PC-98 is Japanese.
    "trans": "fr",       // The International Phonetic Alphabet comes from Paris.
};

function flagName(layout) {
    if (!layout) {
        return "";
    }
    const name = layout.toLowerCase();
    if (exceptions.hasOwnProperty(name)) {
        return exceptions[name];
    }
    return /^[a-z]{2}$/.test(name) ? name : "";
}
