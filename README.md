<!--
    SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
    SPDX-License-Identifier: CC0-1.0
-->

# Flagpole

Keyboard layout indicator with vector flags.

**Plasma's built-in indicator draws its flags as emoji: font characters that
turn blurry at panel size.** Flagpole shows real vector flags instead, crisp at
every size. Otherwise it works like the built-in indicator: click or scroll to
switch layouts, right-click to pick one from a menu.

## Flag sets

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/flag-sets-dark.png">
  <img alt="The four flag sets in a system tray, each with ten example flags" src="docs/flag-sets-light.png" width="863">
</picture>
</p>

The Breeze sets are drawn to match Plasma's Breeze icons. Each layout shows
the flag of the country it belongs to or comes from, such as Mexico's for Latin
American Spanish; Esperanto shows its own flag. Layouts without a country, such
as a custom layout, show their label instead.

## Label over flag

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/label-over-flag-dark.png">
  <img alt="A flag in a system tray, without and with the layout's label over it" src="docs/label-over-flag-light.png" width="440">
</picture>
</p>

Both options are in the widget's settings:

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/settings-dark.png">
  <img alt="Flagpole's settings: a preview of the keyboard layouts, the flag set and the label" src="docs/settings-light.png" width="440">
</picture>
</p>

## Installation

Flagpole needs KDE Plasma 6.6 or later.

1. Download this repository and run `tools/install.sh` in its folder. This
   restarts Plasma's desktop shell, so the panels flicker for a moment.
2. Right-click the system tray's arrow → **Configure System Tray…** →
   **Entries**. Set **Flagpole** to *Shown when relevant* and **Keyboard
   Layout** to *Disabled*.

To update, run `tools/install.sh` from a newer copy; your settings are kept. To
uninstall, run `kpackagetool6 -t Plasma/Applet -r pro.maxalt.flagpole`, log out
and back in, and set **Keyboard Layout** back to *Shown when relevant*.

## Development

- `tools/install.sh` also installs the working copy for testing.
- `python3 tools/flags` makes the flag sets. It downloads Twemoji and Circle
  Flags at the releases pinned in `tools/flags/upstream.py` and draws the
  Breeze sets. It needs Python 3.11 or later and nothing else.
- `python3 tools/translations.py` updates the translations in `po/` after a
  change to the strings. It needs GNU gettext.
- `tools/check.sh` runs the linters and checks the licensing.

## License

Flagpole is licensed under the [GNU GPL v3 or later](LICENSE). Flag artwork:
[Twemoji](https://github.com/jdecked/twemoji) (CC-BY 4.0),
[Circle Flags](https://github.com/HatScripts/circle-flags) (MIT), and the
Breeze sets (CC-BY 4.0, emblems adapted from Twemoji). Twemoji has no Esperanto
flag, so Flagpole draws one in its style. Each set's license, which names such
flags, is in its folder under `package/contents/flags/`.
