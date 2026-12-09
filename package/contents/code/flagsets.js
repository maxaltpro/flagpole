/*
 * SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

/*
 * The flag sets shipped with Flagpole, in the order shown in the settings.
 * Files live in contents/flags/<id>/<region code>.svgz (see tools/fetch-flags.sh),
 * or, for a set drawn for the fixed icon sizes in `sizes`, in
 * contents/flags/<id>/<size>/<region code>.svgz (see tools/breeze-flags).
 * `layoutFlags` optionally maps layouts without a country (see layoutmap.js)
 * to a file name in the set, e.g. a language flag.
 */

.pragma library

.import "layoutmap.js" as LayoutMap

const defaultSetId = "breeze-rounded";

const sets = [
    { id: "twemoji", name: "Twemoji" },
    { id: "circle-flags", name: "Circle Flags", layoutFlags: { "ara": "lang-ar", "epo": "lang-eo" } },
    { id: "flag-icons", name: "Flag Icons" },
    { id: "breeze", name: "Breeze", sizes: [16, 22, 32] },
    { id: "breeze-rounded", name: "Breeze Rounded", sizes: [16, 22, 32] },
];

/* The set with the given id, or the default set if there is none. */
function find(id) {
    return sets.find(set => set.id === id) || sets.find(set => set.id === defaultSetId);
}

/*
 * Path of the flag for an XKB layout (e.g. "us") relative to the package's
 * contents/ directory, or "" when the layout has no flag. The file may still
 * be missing from the set. From a set with fixed sizes, this is the flag drawn
 * for `size` pixels, or else for the closest size below it.
 */
function flagPath(setId, layout, size) {
    const set = find(setId);
    const name = (set.layoutFlags && set.layoutFlags[layout]) || LayoutMap.regionForLayout(layout);
    if (!name) {
        return "";
    }
    const dir = set.sizes ? set.sizes.reduce((best, s) => s <= size ? s : best, set.sizes[0]) + "/" : "";
    return "flags/" + set.id + "/" + dir + name + ".svgz";
}

/* Whether the set is drawn for fixed icon sizes, to be shown unscaled. */
function hasSizes(setId) {
    return find(setId).sizes !== undefined;
}
