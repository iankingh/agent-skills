#!/usr/bin/env python3
"""Chronologically rename photos to YYYYMMDD_0001 and videos to movie_YYYYMMDD_0001 per event folder.

Only folders whose name starts with 8 digits (`YYYYMMDD ...`) are renamed; review folders and
other folders are left untouched. The CSV manifest is written before any rename so the run can
be undone with restore_from_manifest.py.

Usage:
  python3 rename_by_time.py --base ~/Pictures/Pictures --times /tmp/media_times.json \
    --manifest /tmp/rename_manifest.csv [--dry-run]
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
EVENT_DIR = re.compile(r"^(\d{8})")
FIELDS = ["folder", "old_name", "new_name", "is_video", "ts", "ts_source"]


def plan_folder(folder: str, f_items: list) -> list:
    date_prefix = EVENT_DIR.match(folder).group(1)
    photos = sorted((x for x in f_items if not x["isVideo"]), key=lambda x: (x["ts"], x["name"]))
    videos = sorted((x for x in f_items if x["isVideo"]), key=lambda x: (x["ts"], x["name"]))
    ops = []
    for seq, p in enumerate(photos, 1):
        ext = os.path.splitext(p["name"])[1]
        ops.append({"folder": folder, "old_name": p["name"], "new_name": f"{date_prefix}_{seq:04d}{ext}",
                    "is_video": False, "ts": p["ts"], "ts_source": p["tsSource"]})
    for seq, v in enumerate(videos, 1):
        ext = os.path.splitext(v["name"])[1]
        ops.append({"folder": folder, "old_name": v["name"], "new_name": f"movie_{date_prefix}_{seq:04d}{ext}",
                    "is_video": True, "ts": v["ts"], "ts_source": v["tsSource"]})
    return ops


def conflicts(fdir: str, ops: list) -> list:
    """Targets that already exist as files which are not part of this rename batch."""
    renaming = {op["old_name"].lower() for op in ops}
    existing = {fn.lower() for fn in os.listdir(fdir)}
    issues = [op["new_name"] for op in ops
              if op["new_name"].lower() in existing and op["new_name"].lower() not in renaming]
    missing = [op["old_name"] for op in ops if not os.path.exists(os.path.join(fdir, op["old_name"]))]
    return issues + [f"(missing source) {m}" for m in missing]


def apply_folder(fdir: str, ops: list) -> None:
    """Two-phase rename through unique temp names; roll back the folder on any failure."""
    stage1, stage2 = [], []
    try:
        for idx, op in enumerate(ops):
            src = os.path.join(fdir, op["old_name"])
            tmp = os.path.join(fdir, f"__tmp_mv_{idx:05d}_{uuid.uuid4().hex[:8]}")
            os.rename(src, tmp)
            stage1.append((src, tmp))
        for (src, tmp), op in zip(stage1, ops):
            dst = os.path.join(fdir, op["new_name"])
            if os.path.exists(dst):
                raise FileExistsError(dst)
            os.rename(tmp, dst)
            stage2.append((tmp, dst))
    except Exception:
        for tmp, dst in reversed(stage2):
            os.rename(dst, tmp)
        for src, tmp in reversed(stage1):
            os.rename(tmp, src)
        raise


def verify(base: str) -> None:
    p_pat = re.compile(r"^(\d{8})_(\d{4,})\.[a-z0-9]+$", re.I)
    v_pat = re.compile(r"^movie_(\d{8})_(\d{4,})\.[a-z0-9]+$", re.I)
    p_total = v_total = bad = gaps = tmps_left = 0
    for d in sorted(os.listdir(base)):
        dp = os.path.join(base, d)
        if d in SKIP_DIRS or not os.path.isdir(dp) or not EVENT_DIR.match(d):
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
    print(f"Verified photos: {p_total}, videos: {v_total}, sum: {p_total + v_total}")
    print(f"Bad names: {bad}, Sequence gaps: {gaps}, Leftover temps: {tmps_left}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Rename event folder photos (YYYYMMDD_0001) and videos (movie_YYYYMMDD_0001) by capture time.")
    parser.add_argument("--base", default=os.path.expanduser("~/Pictures/Pictures"))
    parser.add_argument("--times", required=True, help="JSON output from extract_media_times.swift")
    parser.add_argument("--manifest", required=True, help="Output CSV restore manifest path")
    parser.add_argument("--dry-run", action="store_true", help="Only report the plan; do not rename")
    args = parser.parse_args()

    base = os.path.expanduser(args.base)
    with open(args.times, encoding="utf-8") as f:
        items = json.load(f)

    by_folder = defaultdict(list)
    for x in items:
        by_folder[x["folder"]].append(x)

    plan, skipped, blocked = {}, [], {}
    for folder, f_items in sorted(by_folder.items()):
        if folder in SKIP_DIRS or not EVENT_DIR.match(folder):
            skipped.append(folder)
            continue
        ops = plan_folder(folder, f_items)
        if not any(op["old_name"] != op["new_name"] for op in ops):
            continue
        issues = conflicts(os.path.join(base, folder), ops)
        if issues:
            blocked[folder] = issues
            continue
        plan[folder] = ops

    rows = [op for ops in plan.values() for op in ops]
    for folder in skipped:
        print(f"SKIP (not a YYYYMMDD event folder): {folder}")
    for folder, issues in blocked.items():
        print(f"BLOCKED {folder}: {', '.join(issues[:5])}")

    if args.dry_run:
        print(f"Dry run: {len(plan)} folders / {len(rows)} files would be renamed")
    else:
        with open(args.manifest, "x", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
            f.flush()
            os.fsync(f.fileno())
        for folder, ops in plan.items():
            apply_folder(os.path.join(base, folder), ops)
        print(f"Folders updated: {len(plan)}")
        verify(base)
        print(f"Manifest written: {args.manifest}")


if __name__ == "__main__":
    main()
