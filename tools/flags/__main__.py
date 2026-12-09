# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Makes Flagpole's flag sets in package/contents/flags/<set>/: fetches
Twemoji and Circle Flags (upstream.py), and draws the two Breeze sets
(breeze.py) from the Twemoji set.

Usage, from the repository root:

    python3 tools/flags [SET...]     make the given sets, all by default:
                                     twemoji, circle-flags, breeze
    python3 tools/flags --dump CODE  list a Twemoji flag's elements
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import breeze
import twemoji
import upstream

FLAGS = Path(__file__).resolve().parents[2] / "package" / "contents" / "flags"

# In the order they are made: the Breeze sets need the Twemoji set.
MAKERS = {
    "twemoji": lambda: {"twemoji": upstream.twemoji()},
    "circle-flags": lambda: {"circle-flags": upstream.circle_flags()},
    "breeze": breeze.make,
}


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="flags",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("sets", nargs="*", metavar="SET", help=", ".join(MAKERS))
    parser.add_argument(
        "--dump", metavar="CODE", help="list a Twemoji flag's elements and exit"
    )
    args = parser.parse_args()
    for name in args.sets:
        if name not in MAKERS:
            parser.error(f"unknown set {name} (known: {', '.join(MAKERS)})")

    twemoji.directory = FLAGS / "twemoji"
    if args.dump:
        breeze.dump(args.dump)
        return
    for name, make in MAKERS.items():
        if args.sets and name not in args.sets:
            continue
        # Everything is made before anything is written, so that a failed
        # download keeps the old set.
        try:
            sets = make()
        except (OSError, ValueError) as e:
            sys.exit(f"{name}: {e}")
        for set_id, files in sets.items():
            out = FLAGS / set_id
            shutil.rmtree(out, ignore_errors=True)
            for path, data in files.items():
                (out / path).parent.mkdir(parents=True, exist_ok=True)
                (out / path).write_bytes(data)
            flags = {Path(path).stem for path in files if path.endswith(".svg")}
            print(f"{set_id}: {len(flags)} flags")


if __name__ == "__main__":
    main()
