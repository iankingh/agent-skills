#!/usr/bin/env python3
"""Scan target image directory, detect exact SHA-256 duplicates, and split untagged images into disjoint shards.

Usage:
  python3 scan_and_shard.py --target ~/Pictures/技術 --out /path/to/scratch --shards 6
"""

import argparse
import hashlib
import json
import os
import re
from collections import defaultdict

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic"}
TAG_PATTERN = re.compile(r"^\[([^\]]+)\]_")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def group_key(filename: str) -> str:
    """Group consecutive shots by date prefix (YYYYMMDD) or leading non-digit prefix."""
    m = re.match(r"^(\d{8})", filename)
    if m:
        return m.group(1)
    m = re.match(r"^([^\d_\-\.]+)", filename)
    if m:
        return m.group(1).strip()
    return filename[:6]


def build_balanced_shards(files: list[str], num_shards: int) -> list[list[str]]:
    if not files:
        return [[] for _ in range(num_shards)]
    num_shards = max(1, min(num_shards, len(files)))
    # Group contiguous files sharing the same group_key so burst shots stay together
    groups: list[list[str]] = []
    for fn in files:
        k = group_key(fn)
        if not groups or group_key(groups[-1][0]) != k:
            groups.append([fn])
        else:
            groups[-1].append(fn)

    target_size = len(files) / num_shards
    shards: list[list[str]] = []
    cur: list[str] = []
    for g in groups:
        if cur and len(shards) < num_shards - 1 and len(cur) + len(g) / 2 >= target_size:
            shards.append(cur)
            cur = []
        cur.extend(g)
    if cur:
        shards.append(cur)

    # If fewer shards than requested (e.g. one huge group), split largest shard cleanly
    while len(shards) < num_shards:
        idx = max(range(len(shards)), key=lambda i: len(shards[i]))
        big = shards[idx]
        if len(big) < 2:
            break
        mid = len(big) // 2
        shards[idx : idx + 1] = [big[:mid], big[mid:]]
    return shards


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan directory, detect exact duplicates, and create disjoint shards.")
    parser.add_argument("--target", default=os.path.expanduser("~/Pictures/技術"), help="Target image directory")
    parser.add_argument("--out", required=True, help="Output scratch directory for JSON manifests")
    parser.add_argument("--shards", type=int, default=6, help="Number of disjoint shards")
    args = parser.parse_args()
    target = os.path.expanduser(args.target)
    out_dir = os.path.expanduser(args.out)

    os.makedirs(out_dir, exist_ok=True)
    entries = sorted(os.listdir(target))

    subdirs = []
    tagged_files = []
    untagged_images = []
    non_images = []

    for name in entries:
        if name == ".DS_Store":
            continue
        full = os.path.join(target, name)
        if os.path.isdir(full):
            count = sum(1 for x in os.listdir(full) if x != ".DS_Store")
            subdirs.append({"name": name, "item_count": count})
            continue
        if not os.path.isfile(full):
            continue
        ext = os.path.splitext(name)[1].lower()
        if TAG_PATTERN.match(name):
            tagged_files.append(name)
        elif ext in IMAGE_EXTS:
            untagged_images.append(name)
        else:
            non_images.append(name)

    # SHA-256 hashing for exact duplicates
    tagged_hashes: dict[str, list[str]] = defaultdict(list)
    for name in tagged_files:
        tagged_hashes[sha256_file(os.path.join(target, name))].append(name)

    matched_tagged = []
    untagged_by_hash: dict[str, list[str]] = defaultdict(list)
    for name in untagged_images:
        h = sha256_file(os.path.join(target, name))
        if h in tagged_hashes:
            matched_tagged.append({"untagged": name, "matched_tagged": tagged_hashes[h][0], "sha256": h})
        else:
            untagged_by_hash[h].append(name)

    within_untagged = []
    unique_untagged = []
    for h, group in untagged_by_hash.items():
        group_sorted = sorted(group)
        primary = group_sorted[0]
        unique_untagged.append(primary)
        if len(group_sorted) > 1:
            within_untagged.append({"primary": primary, "duplicates": group_sorted[1:], "sha256": h})

    unique_untagged.sort()
    shards = build_balanced_shards(unique_untagged, args.shards)

    with open(os.path.join(out_dir, "exact_dups.json"), "w", encoding="utf-8") as f:
        json.dump({"matched_tagged": matched_tagged, "within_untagged": within_untagged}, f, ensure_ascii=False, indent=2)

    with open(os.path.join(out_dir, "non_images.json"), "w", encoding="utf-8") as f:
        json.dump(non_images, f, ensure_ascii=False, indent=2)

    shard_info = []
    for i, shard_files in enumerate(shards, 1):
        shard_path = os.path.join(out_dir, f"shard_{i}.json")
        with open(shard_path, "w", encoding="utf-8") as f:
            json.dump(shard_files, f, ensure_ascii=False, indent=2)
        shard_info.append({
            "shard": f"shard_{i}.json",
            "count": len(shard_files),
            "first": shard_files[0] if shard_files else None,
            "last": shard_files[-1] if shard_files else None,
        })

    summary = {
        "target": target,
        "total_top_level_files": len(tagged_files) + len(untagged_images) + len(non_images),
        "tagged_count": len(tagged_files),
        "untagged_image_count": len(untagged_images),
        "non_image_count": len(non_images),
        "exact_dup_matched_tagged": len(matched_tagged),
        "exact_dup_within_untagged_groups": len(within_untagged),
        "exact_dup_within_untagged_extra_files": sum(len(g["duplicates"]) for g in within_untagged),
        "unique_untagged_in_shards": len(unique_untagged),
        "subdirs_untouched": subdirs,
        "shards": shard_info,
    }
    with open(os.path.join(out_dir, "scan_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
