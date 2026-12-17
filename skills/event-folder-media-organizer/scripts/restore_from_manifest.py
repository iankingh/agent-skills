#!/usr/bin/env python3
"""Safely restore moved files from a move_manifest JSON back to their original paths without overwriting.

Usage:
  python3 restore_from_manifest.py --manifest /tmp/dup_move_manifest.json
"""

import argparse
import json
import os
import shutil


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore moved photos/videos using a JSON manifest.")
    parser.add_argument("--manifest", required=True, help="Path to move_manifest*.json")
    args = parser.parse_args()

    with open(args.manifest, encoding="utf-8") as f:
        rows = json.load(f)

    restored = gone = conflicts = 0
    for r in rows:
        src, dst = r["src"], r["dst"]
        if not os.path.exists(dst):
            gone += 1
            continue
        if os.path.exists(src):
            conflicts += 1
            print("CONFLICT (original path already exists):", src)
            continue
        os.makedirs(os.path.dirname(src), exist_ok=True)
        shutil.move(dst, src)
        restored += 1

    print(f"Restored: {restored}, Already removed/moved: {gone}, Conflicts: {conflicts}")


if __name__ == "__main__":
    main()
