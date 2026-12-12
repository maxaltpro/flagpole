// SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
// SPDX-License-Identifier: GPL-3.0-or-later

// Nearly all XKB layouts are named after the ISO 3166-1 alpha-2 code of their
// country, so two-letter names map to themselves. Layouts that are not tied to
// one country (ara, brai, custom, epo, latam) map to no region. Flag sets may
// still provide flags for them (`layoutFlags` in flagsets.js); otherwise the
// widget shows the text label, like the built-in Keyboard Layout widget.

.pragma library

const exceptions = {
    "nec_vndr/jp": "jp", // The NEC PC-98 is Japanese.
    "mao": "nz",         // Older xkeyboard-config releases call Maori this.
};

function regionForLayout(layout) {
    if (!layout) {
        return "";
    }
    const name = layout.toLowerCase();
    if (exceptions.hasOwnProperty(name)) {
        return exceptions[name];
    }
    return /^[a-z]{2}$/.test(name) ? name : "";
}
