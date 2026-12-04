#!/usr/bin/env python3
"""Entrypoint for the Friday 4 December 2026 make.fun entry.

Copies the pre-rendered entry.png into the grader output directory.
Stdlib only: the image grader runs python:3.13-slim with no Pillow and
no system fonts, so this file must not import anything beyond the
standard library.

Output rules, learned the hard way:
- Write only to MAKEFUN_OUTPUT_DIR when it is set.
- Never write to MAKEFUN_BOT_DIR: it is read-only in the grader.
- Fall back to the directory holding this file.
- The copied file gets mode 0644.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def output_dir():
    """Resolve the one writable destination, in priority order.

    MAKEFUN_OUTPUT_DIR wins whenever it is set. MAKEFUN_BOT_DIR is
    deliberately never used as a destination: the grader mounts it
    read-only, and any write there fails the run.
    """
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out:
        return out
    return HERE


def main():
    target_dir = output_dir()
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    shutil.copyfile(SOURCE, target)
    try:
        os.chmod(target, 0o644)
    except OSError:
        pass
    print("wrote %s" % target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
