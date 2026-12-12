<!--
    SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
    SPDX-License-Identifier: CC0-1.0
-->

# AGENTS.md

Flagpole is a keyboard layout indicator for the KDE Plasma 6 panel that shows
vector country flags. It behaves like the built-in Keyboard Layout widget
(plasma-desktop/applets/keyboardlayout); only the flags differ.

## Layout

- `package/`: the widget, a `Plasma/Applet` package with the id
  `pro.maxalt.flagpole`.
  - `contents/ui/main.qml`: the widget. `FlagIcon.qml`: what it shows for a
    layout: the flag, optionally with the label over it, or the label alone
    when the set has no flag. `configGeneral.qml`: the settings page.
  - `contents/code/flagsets.js`: the flag sets (id, name, project URL, fixed
    sizes). `layoutmap.js`: XKB layout names to flag names.
  - `contents/config/main.xml`: the settings and their defaults.
  - `contents/flags/<set>/`: the flags as `.svg`, plus the set's `LICENSE`.
  - `contents/locale/`: the compiled translations, where Plasma looks for a
    widget's translations.
  - `contents/icons/flagpole.svg`: the widget's icon, on the 48 px grid of
    the Breeze app icons. `metadata.json` names it as `/icons/flagpole.svg`,
    a path within `contents/`; `main.qml` also sets it as `Plasmoid.icon`.
- `po/`: the translation template and catalogs, one per language.
- `tools/install.sh`: installs or updates the widget for the current user.
- `tools/flags/`: makes the flag sets.
- `tools/translations.py`: updates the translations.
- `tools/check.sh`: the checks to run before each commit.
- `.github/workflows/ci.yml`: the CI workflow.
- `docs/`: the README screenshots.
- `LICENSES/` and `REUSE.toml`: licensing, per the REUSE specification.
  `LICENSE` repeats the GPL for GitHub, which looks for it there.

## Flag sets

- Everything under `package/contents/flags/` is generated: never edit it by
  hand. Change `tools/flags`, rerun it, and commit both together.
- A layout's flag stands for the country the layout belongs to or comes
  from, not the country of its user. Most XKB layouts are named after their
  country's ISO 3166-1 code, and so are the flags; `layoutmap.js` maps the
  other layouts, Esperanto to its own flag, `epo`. `tools/flags/layouts.py`
  reads that list, with the XKB rules files, to know which flags each set
  needs. Layouts without a country (`bqn`, `ancient`, `custom`) have no flag,
  and the widget shows their label.
- `python3 tools/flags [SET...]` makes the sets: `twemoji`, `circle-flags` and
  `breeze`, all by default. It needs Python 3.11 or later and only the
  standard library.
  - Twemoji and Circle Flags are downloaded at the releases pinned in
    `upstream.py`. Only the flags the widget can show are kept.
  - A flag missing from one of those sets is drawn in its style by
    `generated.py`, which the set's `LICENSE` credits: so far Twemoji's
    Esperanto flag. The tool fails when a set lacks a flag that no one has
    drawn.
  - `breeze` draws both Breeze sets (`breeze.py`), with emblems from the
    Twemoji set in the package. `flags.py` picks them by element number, so
    check those when updating Twemoji; `--dump CODE` lists them.
  - The Breeze flags are drawn on the pixel grid of each icon size (16, 22,
    32, `FLAG_SIZES` in `canvas.py`). `FlagIcon.qml` picks the size with
    `Kirigami.Units.iconSizes.roundedIconSize` and shows it unscaled.
  - New Breeze flags go in `flags.py`, registered with `@flag`.
- A new set needs an entry in `flagsets.js`, a `LICENSE` in its folder, an
  annotation in `REUSE.toml`, and a credit in the README's License section.
- The default set is `defaultSetId` in `flagsets.js` and the `flagSet` default
  in `config/main.xml`. Keep the two the same.

## Translations

- The domain is `plasma_applet_pro.maxalt.flagpole`. Plasma loads it from
  `package/contents/locale/`, which is generated: never edit it by hand.
- After changing a user-visible string, run `python3 tools/translations.py`:
  it updates the template and the catalogs in `po/`, compiles them into the
  package, and copies the translations of `metadata.json`'s description and
  author task into it. Fill in the new strings in every catalog, rerun it, and
  commit the strings, `po/`, `package/contents/locale/` and `metadata.json`
  together. The tool fails while any catalog has gaps.
- The catalogs cover the languages of Plasma's built-in Keyboard Layout widget.
  Reuse KDE's own translations of the same terms, as installed under
  `/usr/share/locale`, so that the widget reads like the rest of Plasma.
- `flagsets.js` is not a library (`.pragma library`), so that it can call
  `i18nc` for the set names. A file with a `FlagIcon` in a delegate needs
  `pragma ComponentBehavior: Bound`: without it, `i18nc` is not found there and
  no flag is shown.

## Compatibility

Flagpole supports the Plasma, KDE Frameworks and Qt of the newest Kubuntu LTS
release and later: Plasma 6.6, Frameworks 6.24 and Qt 6.10 in Kubuntu 26.04.
Plasma's minimum is `X-Plasma-API-Minimum-Version` in `metadata.json`, written
as `x.y.0`. Do not use a newer API without a version check and a fallback.

Plasma's `BadgeOverlay`, the label badge, is a `Kirigami.Badge` since Plasma
6.7 and a plain `Rectangle` in 6.6. Set only the properties both have, or check
for the property first: assigning one that does not exist fails to load the
widget. Mark such a check with `// qmllint disable missing-property`.

## Testing

There are no automated tests. `tools/install.sh` copies the working copy over
the installed widget and restarts plasmashell, so it disturbs the running
desktop: ask before you run it in someone's session.

`tools/check.sh` runs the checks: ruff, shellcheck, qmllint, `msgfmt --check`
and `reuse lint`. It accepts no qmllint warnings but those for what Plasma
provides at run time: the unqualified `i18n` functions and the settings in
`Plasmoid.configuration`.

CI runs on pushes to `main` and on pull requests, in Ubuntu 26.04 containers.
It has two jobs: "Linting" rejects single-quoted `i18n` strings in QML, which
KDE's translation tools do not support, and "Licensing" runs `reuse lint`.

## Conventions

- Commits follow Conventional Commits, `type(scope): description`. The scopes
  in use are `ui`, `flags`, `tools` and `metadata`. README and screenshot
  changes use `docs`, and CI changes use `ci`.
- Versions follow Semantic Versioning, set by what changed since the last
  release. Raising the Plasma minimum is a breaking change.
<!-- REUSE-IgnoreStart -->
- Every source file starts with SPDX headers:
  `SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>` and
  `SPDX-License-Identifier: GPL-3.0-or-later` (CC0-1.0 for documentation and
  repository tooling, such as the CI workflow and `.gitignore`). The years
  become a range, as in "2026–2028", once the project spans several. Files that
  cannot hold comments, and the flags, are annotated in `REUSE.toml`.
<!-- REUSE-IgnoreEnd -->
- Follow the style of the surrounding code. ruff formats and lints the Python
  tools.
- Comments explain why, not what; obvious code gets none. They are line
  comments (`//`, `#`) in full sentences, with American spelling. No
  documentation comments (`/*! */`, `/** */`, docstrings), change history or
  commented-out code. A workaround links the upstream bug, if there is one. The
  only marker is `TODO:`.
- The description in `metadata.json` has at most six words and says what the
  widget does, not how it is built. The README and the GitHub repository repeat
  it.
- Every user-visible string goes through `i18nc` with a context, in double
  quotes. No emoji anywhere.
- Icons in the interface come from the current icon theme, by name. Only the
  flags and the widget's own icon are bundled.
- Flagpole is not a KDE project: bugs go to its GitHub issues, and nothing in it
  asks for donations.
- Changes to how things look need the maintainer's visual review before they
  are committed. This covers flag artwork, the widget, the settings page and
  the screenshots. Render previews and leave the change uncommitted.

## Screenshots

`docs/*-light.png` and `docs/*-dark.png` are rendered at 2x with transparent
backgrounds. In the README, each image's `width` is half its pixel width.
Retake them when the flags, the label badge or the settings page change.
