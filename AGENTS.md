# AGENTS.md

Flagpole is a keyboard layout indicator for the KDE Plasma 6 panel that shows
vector country flags. It behaves like the built-in Keyboard Layout widget
(plasma-desktop/applets/keyboardlayout); only the flags differ.

## Layout

- `package/`: the widget, a `Plasma/Applet` package with the id
  `pro.maxalt.flagpole`.
  - `contents/ui/main.qml`: the widget. `FlagIcon.qml`: one flag, with an
    optional label badge. `configGeneral.qml`: the settings page.
  - `contents/code/flagsets.js`: the flag sets (id, name, project URL, fixed
    sizes, extra flags for layouts without a country). `layoutmap.js`: XKB
    layout names to region codes.
  - `contents/config/main.xml`: the settings and their defaults.
  - `contents/flags/<set>/`: the flags as `.svgz`, plus the set's `LICENSE`.
- `tools/install.sh`: installs or updates the widget for the current user.
- `tools/fetch-flags.sh`: downloads the upstream flag sets.
- `tools/breeze-flags/`: draws the two Breeze sets.
- `docs/`: the README screenshots.

## Flag sets

- Everything under `package/contents/flags/` is generated: never edit it by
  hand. Change the script that produces it, rerun it, and commit both
  together.
- `tools/fetch-flags.sh` fetches Twemoji, Circle Flags and Flag Icons at the
  versions pinned at its top. It keeps only countries that have an XKB layout.
- `python3 tools/breeze-flags` writes `breeze` and `breeze-rounded`. It needs
  Python 3.11 or later and only the standard library. It takes emblems from
  the Twemoji set, so run `tools/fetch-flags.sh` first.
  - The flags are drawn on the pixel grid of each icon size (16, 22, 32,
    `FLAG_SIZES` in `canvas.py`). `FlagIcon.qml` picks the size with
    `Kirigami.Units.iconSizes.roundedIconSize` and shows it unscaled.
  - New flags go in `flags.py`, registered with `@flag`.
  - The SVG output is deterministic. The `.svgz` bytes can differ between
    zlib builds, so compare the SVG from `--svg DIR` instead.
- A new set needs an entry in `flagsets.js`, a `LICENSE` in its folder, and a
  credit in the README's License section.
- The default set is `defaultSetId` in `flagsets.js` and the `flagSet` default
  in `config/main.xml`. Keep the two the same.

## Compatibility

Flagpole supports Plasma 6.0 and later (`X-Plasma-API-Minimum-Version`). Do
not use a newer API without a fallback. Breeze Rounded uses an SVG mask, which
needs Qt 6.7. Earlier versions show the set with square corners.

## Testing

There are no automated tests. `tools/install.sh` copies the working copy over
the installed widget and restarts plasmashell, so it disturbs the running
desktop: ask before you run it in someone's session.

Checks:

- Python: `ruff format --check tools/breeze-flags` and
  `ruff check tools/breeze-flags`.
- Shell: `shellcheck -S warning tools/*.sh`.
- QML: `qmllint`. The only expected warnings are unqualified access to the
  `i18n` functions, which Plasma's localization context provides.

## Conventions

- Commits follow Conventional Commits, `type(scope): description`. The scopes
  in use are `ui`, `flags`, `tools` and `metadata`. README and screenshot
  changes use `docs`.
- Every source file starts with SPDX headers:
  `SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>` and
  `SPDX-License-Identifier: GPL-3.0-or-later`.
- Follow the style of the surrounding code. Comments explain why, not what.
  Every user-visible string goes through `i18nc` with a context. No emoji.
- Changes to how things look need the maintainer's visual review before they
  are committed. This covers flag artwork, the widget, the settings page and
  the screenshots. Render previews and leave the change uncommitted.

## Screenshots

`docs/*-light.png` and `docs/*-dark.png` are rendered at 2x with transparent
backgrounds. In the README, each image's `width` is half its pixel width.
Retake them when the flags, the display styles or the settings page change.
