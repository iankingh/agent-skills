#!/usr/bin/env python3
"""Move same-folder duplicate photos (dHash==0) and duplicate videos (same size + stream mid-hash) to a review folder.

Usage:
  python3 dedupe_media.py --base ~/Pictures/Pictures --dhashes /tmp/photo_dhashes.json --dest-name 重複待刪除 --manifest /tmp/dup_manifest.json [--dry-run]
"""

import argparse
import hashlib
import json
import os
import re
import shutil
from collections import defaultdict

SKIP_DIRS = {"_模糊待確認", "模糊待確認2", "模糊待確認3", "模糊待確認4", "重複待刪除"}
VID_EXTS = {".mov", ".mp4", ".m4v"}


def name_rank(fn: str) -> int:
    stem = os.path.splitext(fn)[0]
    if "__根目錄" in stem:
        return 1
    if re.search(r" \d+$", stem):
        return 2
    if re.match(r"^\d{14}_\d+$", stem):
        return 3
    if re.match(r"^IMG_\d+$", stem, re.I):
        return 4
    if re.match(r"^\d{14}$", stem):
        return 5
    return 6


def mid_hash(path: str, sz: int) -> str:
    with open(path, "rb") as f:
        f.seek(sz // 4)
        return hashlib.sha256(f.read(min(262144, sz))).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Deduplicate photos (dHash) and videos (size + stream hash) per folder.")
    parser.add_argument("--base", default=os.path.expanduser("~/Pictures/Pictures"))
    parser.add_argument("--dhashes", required=True, help="JSON output from dhash_photos.swift")
    parser.add_argument("--dest-name", default="重複待刪除")
    parser.add_argument("--manifest", required=True, help="Output restore manifest JSON path")
    parser.add_argument("--dry-run", action="store_true", help="Only report duplicates; do not move files")
    args = parser.parse_args()

    base = os.path.expanduser(args.base)
    dest_dir = os.path.join(base, args.dest_name)
    skip = SKIP_DIRS | {args.dest_name}

    with open(args.dhashes, encoding="utf-8") as f:
        photos = json.load(f)

    planned = set()

    def safe_move(folder: str, fname: str):
        src = os.path.join(base, folder, fname)
        if not os.path.exists(src):
            return None
        m = re.match(r"^(\d{8})", folder)
        dp = m.group(1) if m else "00000000"
        target_name = fname if fname.startswith(dp) else f"{dp}_{fname}"
        stem, ext = os.path.splitext(target_name)
        dst = os.path.join(dest_dir, target_name)
        suf = 2
        while os.path.exists(dst) or dst in planned:
            target_name = f"{stem}_{suf}{ext}"
            dst = os.path.join(dest_dir, target_name)
            suf += 1
        planned.add(dst)
        if not args.dry_run:
            os.makedirs(dest_dir, exist_ok=True)
            shutil.move(src, dst)
        return {"src": src, "dst": dst, "folder": folder, "moved_name": fname, "new_name": target_name}

    manifest = []

    def write_manifest() -> None:
        with open(args.manifest, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)

    p_moved = 0
    v_total = 0
    v_moved = 0
    v_bytes = 0
    try:
        # 1. Photo duplicates (exact dHash == 0 within same folder)
        p_groups = defaultdict(list)
        for p in photos:
            p_groups[(p["folder"], p["hash"])].append(p)

        for (folder, _), grp in sorted(p_groups.items()):
            if len(grp) <= 1:
                continue
            grp_sorted = sorted(grp, key=lambda x: (-(x["w"] * x["h"]), -x["size"], -name_rank(x["name"]), x["name"]))
            keeper = grp_sorted[0]
            for dup in grp_sorted[1:]:
                rec = safe_move(folder, dup["name"])
                if rec:
                    rec.update({"type": "photo", "keeper": keeper["name"], "size": dup["size"]})
                    manifest.append(rec)
                    p_moved += 1
                    # Keep the manifest current so an interrupted run can still be restored.
                    if not args.dry_run and len(manifest) % 50 == 0:
                        write_manifest()

        # 2. Video duplicates (same size + verified stream mid-hash within same folder)
        v_by_f_sz = defaultdict(list)
        for d in sorted(os.listdir(base)):
            dp = os.path.join(base, d)
            if d in skip or not os.path.isdir(dp):
                continue
            for fn in sorted(os.listdir(dp)):
                if os.path.splitext(fn)[1].lower() in VID_EXTS:
                    fp = os.path.join(dp, fn)
                    sz = os.path.getsize(fp)
                    v_by_f_sz[(d, sz)].append((fn, fp, sz))
                    v_total += 1

        for (folder, sz), grp in sorted(v_by_f_sz.items()):
            if len(grp) <= 1:
                continue
            sub = defaultdict(list)
            for fn, fp, _ in grp:
                sub[mid_hash(fp, sz)].append(fn)
            for _, fns in sub.items():
                if len(fns) <= 1:
                    continue
                fns.sort(key=lambda fn: (-name_rank(fn), fn))
                keeper = fns[0]
                for dup_fn in fns[1:]:
                    rec = safe_move(folder, dup_fn)
                    if rec:
                        rec.update({"type": "video", "keeper": keeper, "size": sz})
                        manifest.append(rec)
                        v_moved += 1
                        v_bytes += sz
                        if not args.dry_run and len(manifest) % 50 == 0:
                            write_manifest()
    finally:
        write_manifest()

    verb = "duplicates found (dry run)" if args.dry_run else "duplicates moved"
    print(f"Photos scanned: {len(photos)}, {verb}: {p_moved}")
    print(f"Videos scanned: {v_total}, {verb}: {v_moved} ({v_bytes / (1024**3):.2f} GB)")
    print(f"Manifest written: {args.manifest}")


if __name__ == "__main__":
    main()
