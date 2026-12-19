#!/usr/bin/env python3
"""Build the photo list JSON consumed by analyze_blur.swift / analyze_blur_v2.swift.

Only scans `YYYYMMDD ...` event folders directly under --base and skips review folders.
Each entry uses the path relative to --base as both `id` and `filename`, so the
analyzers can be run with --base as <img_dir>.

Usage:
  python3 build_photo_meta.py --base ~/Pictures/Pictures --out /tmp/photo_meta.json
"""

import argparse
import json
import os
import re

SKIP_DIRS = {"_模糊待確認", "模糊待確認2", "模糊待確認3", "模糊待確認4", "重複待刪除"}
# HEIC/JPEG/PNG only: analyzers decode with ImageIO; videos and screenshots are not analyzed.
IMG_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".webp"}
EVENT_DIR = re.compile(r"^\d{8}")


def main() -> None:
    parser = argparse.ArgumentParser(description="List event-folder photos for the blur analyzers.")
    parser.add_argument("--base", default=os.path.expanduser("~/Pictures/Pictures"))
    parser.add_argument("--out", required=True, help="Output JSON path ([{id, filename, ts}])")
    parser.add_argument("--folder", action="append", default=[],
                        help="Only scan this event folder name (repeatable)")
    args = parser.parse_args()

    base = os.path.expanduser(args.base)
    wanted = set(args.folder)
    metas = []
    folders = 0
    for d in sorted(os.listdir(base)):
        dp = os.path.join(base, d)
        if d in SKIP_DIRS or not os.path.isdir(dp) or not EVENT_DIR.match(d):
            continue
        if wanted and d not in wanted:
            continue
        folders += 1
        for fn in sorted(os.listdir(dp)):
            if fn.startswith(".") or os.path.splitext(fn)[1].lower() not in IMG_EXTS:
                continue
            rel = f"{d}/{fn}"
            metas.append({"id": rel, "filename": rel, "ts": int(os.path.getmtime(os.path.join(dp, fn)))})

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(metas, f, ensure_ascii=False)
    print(f"Event folders: {folders}, photos listed: {len(metas)}")
    print(f"Meta written: {args.out}")


if __name__ == "__main__":
    main()
