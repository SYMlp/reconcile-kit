#!/usr/bin/env python3
"""Registry reconciler: a markdown registry is the desired state, the
directory tree is the actual state, and this script reports the drift
between them — it never edits either side.

Maintaining a registry file by memory does not work; sooner or later someone
creates a directory without registering it, or deletes one without
unregistering it. Instead of trying harder, declare the registry as desired
state and let a dumb, content-blind script report three drift classes:

  UNREGISTERED  directory exists on disk, no row in the registry
  GHOST         registered in the file, directory missing on disk
  INCOMPLETE    registered and present, but missing required marker files
                (e.g. registered research that has a plan.md but never
                produced its report.md — a half-done item hiding as done)

Exit codes: 0 no drift / 1 drift found / 2 bad arguments (argparse) /
3 registry or I/O error. Name comparison is case-sensitive.

Usage:
  python registry_reconcile.py --root path/to/dir
  python registry_reconcile.py --root examples/research --require report.md
  python registry_reconcile.py --root . --registry INDEX.md \
      --slug-pattern "`([^`]+)`" --ignore "_*" --ignore ".git"

The registry is any text file whose lines mention directory slugs; slugs are
extracted with --slug-pattern (default: the first backtick-quoted token per
line). Directories directly under --root are the actual state.
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import sys
from pathlib import Path

DEFAULT_IGNORES = [".git", "_*", ".*"]


def registry_slugs(text: str, pattern: str, any_line: bool) -> list[str]:
    """Extract one slug per registry line matching the pattern (first group).

    By default only markdown table rows (lines starting with '|', excluding
    separator rows) are scanned, so backticked tokens in prose don't get
    mistaken for slugs. --any-line widens the scan to every line.
    """
    try:
        rx = re.compile(pattern)
    except re.error as e:
        raise ValueError(f"bad --slug-pattern: {e}") from e
    slugs: list[str] = []
    for line in text.splitlines():
        if not any_line:
            stripped = line.lstrip()
            if not stripped.startswith("|"):
                continue
            if re.fullmatch(r"[|\s:-]+", stripped):
                continue  # table separator row
        m = rx.search(line)
        if m:
            slug = (m.group(1) if m.groups() else m.group(0)).strip()
            if slug and slug not in slugs:
                slugs.append(slug)
    return slugs


def actual_dirs(root: Path, ignores: list[str]) -> list[str]:
    out = []
    for p in sorted(root.iterdir()):
        if not p.is_dir():
            continue
        if any(fnmatch.fnmatch(p.name, pat) for pat in ignores):
            continue
        out.append(p.name)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, required=True,
                    help="directory holding the registered subdirectories")
    ap.add_argument("--registry", default="INDEX.md",
                    help="registry file, relative to --root or absolute (default: INDEX.md)")
    ap.add_argument("--slug-pattern", default=r"`([^`\s]+)`",
                    help="regex whose first group extracts a slug from a registry line "
                         "(default: first backtick-quoted token)")
    ap.add_argument("--require", action="append", default=[],
                    metavar="FILE",
                    help="marker file each registered directory must contain; "
                         "repeatable (missing any -> INCOMPLETE)")
    ap.add_argument("--ignore", action="append", default=[],
                    metavar="GLOB",
                    help=f"directory name globs to skip (defaults: {DEFAULT_IGNORES})")
    ap.add_argument("--any-line", action="store_true",
                    help="scan every registry line for slugs "
                         "(default: markdown table rows only)")
    args = ap.parse_args()

    root = args.root
    if not root.is_dir():
        print(f"error: --root {root} is not a directory", file=sys.stderr)
        return 3

    reg_path = Path(args.registry)
    if not reg_path.is_absolute():
        reg_path = root / reg_path
    try:
        reg_text = reg_path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: cannot read registry {reg_path}: {e}", file=sys.stderr)
        return 3

    try:
        declared = registry_slugs(reg_text, args.slug_pattern, args.any_line)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 3

    ignores = (args.ignore or []) + DEFAULT_IGNORES
    present = actual_dirs(root, ignores)

    unregistered = [d for d in present if d not in declared]
    ghosts = [s for s in declared if s not in present]
    incomplete: list[tuple[str, list[str]]] = []
    for s in declared:
        if s not in present:
            continue
        missing = [m for m in args.require if not (root / s / m).exists()]
        if missing:
            incomplete.append((s, missing))

    print(f"registry reconcile report — {reg_path}")
    print(f"declared: {len(declared)}  present: {len(present)}"
          f"  (ignoring: {', '.join(ignores)})\n")

    drift = False
    if unregistered:
        drift = True
        print(f"UNREGISTERED ({len(unregistered)}) — on disk, not in registry:")
        for d in unregistered:
            print(f"  + {d}/")
    if ghosts:
        drift = True
        print(f"GHOST ({len(ghosts)}) — registered, no matching directory:")
        for s in ghosts:
            note = ""
            try:
                if (root / s).is_dir():
                    note = "  (a path with this name resolves on disk — name-case mismatch or ignored dir)"
            except (OSError, ValueError):
                pass
            print(f"  - {s}{note}")
    if incomplete:
        drift = True
        print(f"INCOMPLETE ({len(incomplete)}) — present but missing required files:")
        for s, missing in incomplete:
            print(f"  ~ {s}/  (missing: {', '.join(missing)})")

    if not drift:
        print("no drift — registry and disk agree.")
        return 0
    print("\nthis script reports; fixing (register / unregister / finish or"
          " archive) stays a human decision.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
