#!/usr/bin/env python3
"""Chronologically rename photos to YYYYMMDD_0001 and videos to movie_YYYYMMDD_0001 per event folder.

Usage:
  python3 rename_by_time.py --base ~/Pictures/Pictures --times /tmp/media_times.json --manifest /tmp/rename_manifest.csv
"""

import argparse
import csv
import json
import os
import re
import uuid
from collections import defaultdict

SKIP_DIRS = {"_模糊待確認", "模糊待確認2", "模糊待確認3", "模糊待確認4", "重複待刪除"}
IMG_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".webp"}
VID_EXTS = {".mov", ".mp4", ".m4v"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Rename event folder photos (YYYYMMDD_0001) and videos (movie_YYYYMMDD_0001) by capture time.")
    parser.add_argument("--base", default=os.path.expanduser("~/Pictures/Pictures"))
    parser.add_argument("--times", required=True, help="JSON output from extract_media_times.swift")
    parser.add_argument("--manifest", required=True, help="Output CSV restore manifest path")
    args = parser.parse_args()

    base = os.path.expanduser(args.base)
    with open(args.times, encoding="utf-8") as f:
        items = json.load(f)

    by_folder = defaultdict(list)
    for x in items:
        by_folder[x["folder"]].append(x)

    plan = []
    folders_updated = 0
    for folder, f_items in sorted(by_folder.items()):
        m = re.match(r"^(\d{8})", folder)
        date_prefix = m.group(1) if m else "00000000"
        photos = [x for x in f_items if not x["isVideo"]]
        videos = [x for x in f_items if x["isVideo"]]

        photos.sort(key=lambda x: (x["ts"], x["name"]))
        videos.sort(key=lambda x: (x["ts"], x["name"]))

        ops = []
        for seq, p in enumerate(photos, 1):
            ext = os.path.splitext(p["name"])[1]
            ops.append({
                "folder": folder, "old_name": p["name"], "new_name": f"{date_prefix}_{seq:04d}{ext}",
                "is_video": False, "ts": p["ts"], "ts_source": p["tsSource"],
            })
        for seq, v in enumerate(videos, 1):
            ext = os.path.splitext(v["name"])[1]
            ops.append({
                "folder": folder, "old_name": v["name"], "new_name": f"movie_{date_prefix}_{seq:04d}{ext}",
                "is_video": True, "ts": v["ts"], "ts_source": v["tsSource"],
            })

        if any(op["old_name"] != op["new_name"] for op in ops):
            folders_updated += 1
            fdir = os.path.join(base, folder)
            tmps = []
            for idx, op in enumerate(ops):
                src = os.path.join(fdir, op["old_name"])
                tmp = os.path.join(fdir, f"__tmp_mv_{idx:05d}_{uuid.uuid4().hex[:8]}")
                os.rename(src, tmp)
                tmps.append((tmp, os.path.join(fdir, op["new_name"])))
            for tmp, dst in tmps:
                assert not os.path.exists(dst), f"Target already exists: {dst}"
                os.rename(tmp, dst)
            plan.extend(ops)

    with open(args.manifest, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["folder", "old_name", "new_name", "is_video", "ts", "ts_source"])
        w.writeheader()
        w.writerows(plan)

    # Verify continuity across all event folders
    p_pat = re.compile(r"^(\d{8})_(\d{4})\.[a-z0-9]+$", re.I)
    v_pat = re.compile(r"^movie_(\d{8})_(\d{4})\.[a-z0-9]+$", re.I)
    p_total = v_total = bad = gaps = tmps_left = 0
    for d in sorted(os.listdir(base)):
        dp = os.path.join(base, d)
        if d in SKIP_DIRS or not os.path.isdir(dp):
            continue
        p_seqs, v_seqs = [], []
        for fn in sorted(os.listdir(dp)):
            if fn == ".DS_Store":
                continue
            if fn.startswith("__tmp_"):
                tmps_left += 1
                continue
            ext = os.path.splitext(fn)[1].lower()
            if ext in IMG_EXTS:
                p_total += 1
                mm = p_pat.match(fn)
                if not mm or mm.group(1) != d[:8]:
                    bad += 1
                else:
                    p_seqs.append(int(mm.group(2)))
            elif ext in VID_EXTS:
                v_total += 1
                mm = v_pat.match(fn)
                if not mm or mm.group(1) != d[:8]:
                    bad += 1
                else:
                    v_seqs.append(int(mm.group(2)))
        if p_seqs and sorted(p_seqs) != list(range(1, len(p_seqs) + 1)):
            gaps += 1
        if v_seqs and sorted(v_seqs) != list(range(1, len(v_seqs) + 1)):
            gaps += 1

    print(f"Folders updated: {folders_updated}")
    print(f"Verified photos: {p_total}, videos: {v_total}, sum: {p_total + v_total}")
    print(f"Bad names: {bad}, Sequence gaps: {gaps}, Leftover temps: {tmps_left}")
    print(f"Manifest written: {args.manifest}")


if __name__ == "__main__":
    main()
