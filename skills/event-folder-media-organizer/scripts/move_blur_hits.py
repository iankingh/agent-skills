#!/usr/bin/env python3
"""Move blur hits found by analyze_blur(_v2).swift into a flat review folder, never deleting.

Files keep their name with a `YYYYMMDD_` prefix taken from the event folder, so they can be
reviewed side by side. A JSON manifest ({src, dst, ...}) is written for restore_from_manifest.py.

Usage:
  python3 move_blur_hits.py --base ~/Pictures/Pictures --hits /tmp/blur_hits_t1.json \
    --dest-name _模糊待確認 --manifest /tmp/blur_move_manifest_t1.json [--dry-run]
"""

import argparse
import json
import os
import re
import shutil

REVIEW_DIRS = {"_模糊待確認", "模糊待確認2", "模糊待確認3", "模糊待確認4", "重複待刪除"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Move blur hits to a review folder with a restore manifest.")
    parser.add_argument("--base", default=os.path.expanduser("~/Pictures/Pictures"))
    parser.add_argument("--hits", required=True, help="JSON output from analyze_blur(_v2).swift")
    parser.add_argument("--dest-name", default="_模糊待確認",
                        help="Review folder under --base (e.g. _模糊待確認, 模糊待確認2)")
    parser.add_argument("--manifest", required=True, help="Output restore manifest JSON path")
    parser.add_argument("--dry-run", action="store_true", help="Only print the plan; do not move files")
    args = parser.parse_args()

    base = os.path.expanduser(args.base)
    dest_dir = os.path.join(base, args.dest_name)
    with open(args.hits, encoding="utf-8") as f:
        hits = json.load(f).get("hits", [])

    manifest = []
    planned = set()
    missing = skipped = 0
    for h in hits:
        rel = h["filename"]
        folder, _, fname = rel.partition("/")
        if not fname or folder in REVIEW_DIRS:
            skipped += 1
            continue
        src = os.path.join(base, folder, fname)
        if not os.path.exists(src):
            missing += 1
            continue
        m = re.match(r"^(\d{8})", folder)
        dp = m.group(1) if m else "00000000"
        target = fname if fname.startswith(dp) else f"{dp}_{fname}"
        stem, ext = os.path.splitext(target)
        dst = os.path.join(dest_dir, target)
        suf = 2
        while os.path.exists(dst) or dst in planned:
            dst = os.path.join(dest_dir, f"{stem}_{suf}{ext}")
            suf += 1
        planned.add(dst)
        rec = {"src": src, "dst": dst, "folder": folder, "moved_name": fname,
               "new_name": os.path.basename(dst), "type": "photo"}
        for key in ("score", "eyeScore", "reasons", "denoisedInner"):
            if key in h:
                rec[key] = h[key]
        manifest.append(rec)

    if not args.dry_run:
        os.makedirs(dest_dir, exist_ok=True)
        done = []
        for rec in manifest:
            shutil.move(rec["src"], rec["dst"])
            done.append(rec)
            # Keep the manifest current so an interrupted run can still be restored.
            if len(done) % 50 == 0:
                with open(args.manifest, "w", encoding="utf-8") as f:
                    json.dump(done, f, ensure_ascii=False, indent=2)

    with open(args.manifest, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    action = "Planned (dry run)" if args.dry_run else "Moved"
    print(f"Hits: {len(hits)}, {action}: {len(manifest)}, missing: {missing}, skipped: {skipped}")
    print(f"Review folder: {dest_dir}")
    print(f"Manifest written: {args.manifest}")


if __name__ == "__main__":
    main()
