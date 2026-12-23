#!/usr/bin/env python3
"""Verify naming compliance across the target image directory and optional shard logs.

Usage:
  python3 verify_library.py --target ~/Pictures/技術 [--scratch /path/to/scratch]
"""

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}

VALID_MAIN_TAGS = {
    "社群討論",
    "人物",
    "軟體工程",
    "AI與Agent",
    "Java與Spring",
    "架構與維運",
    "職涯與學習",
    "溝通與思考",
    "系統分析與UI",
    "專案管理",
    "測試與品質",
    "資料庫與SQL",
    "前端與API",
    "網路與資安",
    "桌布",
    "非技術_生活",
}

VALID_DISCUSS_SUBTAGS = VALID_MAIN_TAGS - {"社群討論", "人物", "桌布", "非技術_生活"}
ILLEGAL_CHARS = re.compile(r'[/\\:*?"<>|]')
TAG_PATTERN = re.compile(r"^\[([^\]]+)\]_(.*)$")


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit target directory against tech-image-organizer rules.")
    parser.add_argument("--target", default=os.path.expanduser("~/Pictures/技術"), help="Target image directory")
    parser.add_argument("--scratch", default=None, help="Optional scratch directory containing log_shard_*.json")
    parser.add_argument("--include-videos", action="store_true", help="Also audit video files against [movie]_[分類]_ rules")
    args = parser.parse_args()
    target = os.path.expanduser(args.target)
    scratch = os.path.expanduser(args.scratch) if args.scratch else None

    entries = sorted(os.listdir(target))
    images = []
    videos = []
    non_images = []
    subdirs = []

    for name in entries:
        if name == ".DS_Store":
            continue
        full = os.path.join(target, name)
        if os.path.isdir(full):
            subdirs.append(name)
            continue
        if not os.path.isfile(full):
            continue
        ext = os.path.splitext(name)[1].lower()
        if ext in IMAGE_EXTS:
            images.append(name)
        elif ext in VIDEO_EXTS:
            videos.append(name)
            if not args.include_videos:
                non_images.append(name)
        else:
            non_images.append(name)

    counts = Counter()
    untagged = []
    invalid_main = []
    invalid_discuss = []
    invalid_person = []
    illegal_names = []
    duplicates = []
    needs_review = []

    files_to_audit = list(images) + (list(videos) if args.include_videos else [])
    for name in files_to_audit:
        if ILLEGAL_CHARS.search(name):
            illegal_names.append(name)
        if "_重複" in os.path.splitext(name)[0]:
            duplicates.append(name)
        check_name = name
        if args.include_videos and os.path.splitext(name)[1].lower() in VIDEO_EXTS:
            if not name.startswith("[movie]_"):
                untagged.append(name)
                continue
            check_name = name[len("[movie]_"):]
        m = TAG_PATTERN.match(check_name)
        if not m:
            untagged.append(name)
            continue
        tag, rest = m.group(1), m.group(2)
        if tag not in VALID_MAIN_TAGS:
            invalid_main.append(name)
            continue
        counts[tag] += 1
        if tag == "社群討論":
            if "_" not in rest or rest.split("_", 1)[0] not in VALID_DISCUSS_SUBTAGS:
                invalid_discuss.append(name)
        elif tag == "人物":
            if "_" not in rest or not rest.split("_", 1)[0].strip():
                invalid_person.append(name)
            if rest.startswith("待確認_"):
                needs_review.append(name)

    log_check = None
    if scratch and os.path.isdir(scratch):
        log_files = sorted(glob.glob(os.path.join(scratch, "log_shard_*.json")))
        total_logged = 0
        missing_new = []
        leftover_tmp = sorted(glob.glob(os.path.join(scratch, "tmp_*")))
        for lf in log_files:
            with open(lf, encoding="utf-8") as f:
                items = json.load(f)
            total_logged += len(items)
            for item in items:
                if not os.path.exists(os.path.join(target, item["new"])):
                    missing_new.append({"log": os.path.basename(lf), "item": item})
        log_check = {
            "log_files": len(log_files),
            "total_logged": total_logged,
            "missing_new_files": missing_new,
            "leftover_tmp_dirs": [os.path.basename(p) for p in leftover_tmp],
        }

    report = {
        "target": target,
        "total_images": len(images),
        "total_videos": len(videos),
        "non_image_files": len(non_images),
        "subdirs_untouched": subdirs,
        "category_counts": dict(counts.most_common()),
        "violations": {
            "untagged": untagged,
            "invalid_main_tag": invalid_main,
            "invalid_discuss_subtag": invalid_discuss,
            "invalid_person_format": invalid_person,
            "illegal_chars": illegal_names,
        },
        "duplicate_count": len(duplicates),
        "needs_review_count": len(needs_review),
        "needs_review_files": needs_review,
        "log_check": log_check,
        "passed": not (untagged or invalid_main or invalid_discuss or invalid_person or illegal_names)
        and (log_check is None or (not log_check["missing_new_files"] and not log_check["leftover_tmp_dirs"])),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
