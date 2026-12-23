#!/usr/bin/env python3
"""Safely undo moves or renames recorded in a manifest, never overwriting existing files.

Supported manifests:
  * JSON from dedupe_media.py / move_blur_hits.py: [{"src": ..., "dst": ...}, ...]
  * CSV from rename_by_time.py: folder, old_name, new_name (requires --base)

Usage:
  python3 restore_from_manifest.py --manifest /tmp/dup_move_manifest.json [--dry-run]
  python3 restore_from_manifest.py --manifest /tmp/rename_manifest.csv --base ~/Pictures/Pictures [--dry-run]
"""

import argparse
import csv
import json
import os
import shutil
import uuid
from typing import Optional


def load_pairs(manifest: str, base: Optional[str]) -> list:
    """Return (current_path, original_path) pairs."""
    if manifest.lower().endswith(".csv"):
        if not base:
            raise SystemExit("--base is required for CSV rename manifests")
        base = os.path.expanduser(base)
        with open(manifest, encoding="utf-8", newline="") as f:
            return [(os.path.join(base, r["folder"], r["new_name"]), os.path.join(base, r["folder"], r["old_name"]))
                    for r in csv.DictReader(f) if r["old_name"] != r["new_name"]]
    with open(manifest, encoding="utf-8") as f:
        return [(r["dst"], r["src"]) for r in json.load(f)]


def norm_path(path: str) -> str:
    return os.path.normcase(os.path.abspath(path))


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore moved or renamed photos/videos from a manifest.")
    parser.add_argument("--manifest", required=True, help="move_manifest*.json or rename_manifest*.csv")
    parser.add_argument("--base", help="Library root (required for CSV rename manifests)")
    parser.add_argument("--dry-run", action="store_true", help="Only report what would be restored")
    args = parser.parse_args()

    pairs = load_pairs(os.path.expanduser(args.manifest), args.base)

    # Restorable files are first moved to unique temp names so swaps within a folder are safe.
    staged, gone, conflicts = [], 0, 0
    for cur, orig in pairs:
        if not os.path.exists(cur):
            gone += 1
            continue
        staged.append((cur, orig))

    # Iteratively prune conflicted entries so chain restores (A -> B, B -> C where C exists)
    # do not assume a skipped entry will free its current path.
    while True:
        currents = {norm_path(cur) for cur, _ in staged}
        next_staged = []
        removed = False
        for cur, orig in staged:
            # The original path may be occupied by another staged file of this manifest.
            if os.path.exists(orig) and norm_path(orig) not in currents:
                conflicts += 1
                print("CONFLICT (original path already exists):", orig)
                removed = True
                continue
            next_staged.append((cur, orig))
        staged = next_staged
        if not removed:
            break

    restored = len(staged)
    if not args.dry_run and staged:
        stage1, stage2 = [], []
        try:
            for cur, _ in staged:
                tmp = os.path.join(os.path.dirname(cur), f"__tmp_restore_{uuid.uuid4().hex[:12]}")
                shutil.move(cur, tmp)
                stage1.append((cur, tmp))
            for (_, tmp), (_, orig) in zip(stage1, staged):
                parent = os.path.dirname(orig)
                if parent:
                    os.makedirs(parent, exist_ok=True)
                if os.path.exists(orig):
                    raise FileExistsError(f"CONFLICT (original path already exists): {orig}")
                shutil.move(tmp, orig)
                stage2.append((tmp, orig))
        except Exception:
            for tmp, orig in reversed(stage2):
                shutil.move(orig, tmp)
            for cur, tmp in reversed(stage1):
                shutil.move(tmp, cur)
            raise

    action = "Would restore" if args.dry_run else "Restored"
    print(f"{action}: {restored}, Already removed/moved: {gone}, Conflicts: {conflicts}")


if __name__ == "__main__":
    main()
