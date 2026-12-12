"""Read-only verification of an event-album rename map."""
import argparse
import csv
import stat
import sys
from collections import Counter
from pathlib import Path

OLD = "原相對路徑"
NEW = "整理後相對路徑"
KINDS = {"資料夾", "照片", "影片", "其他檔案"}


def relative_path(value):
    if not value or value.startswith("/") or any(
        part in {"", ".", ".."} for part in value.split("/")
    ):
        raise ValueError(f"無效的相對路徑 {value!r}")
    return Path(value)


def verify(mode, root, manifest):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("相簿根目錄必須為資料夾")
    seen = {OLD: set(), NEW: set()}
    totals = Counter()
    with manifest.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source)
        if not {OLD, NEW, "位元組", "項目"}.issubset(rows.fieldnames or []):
            raise ValueError("對照表缺少必要欄位")
        for row in rows:
            try:
                paths = {}
                for column in (OLD, NEW):
                    path = relative_path(row[column])
                    if path in seen[column]:
                        raise ValueError(f"{column}重複：{path}")
                    seen[column].add(path)
                    paths[column] = path
                path = root / paths[OLD if mode == "before" else NEW]
                if path.parent.resolve(strict=True) != path.parent:
                    raise ValueError(f"路徑含符號連結：{path}")
                entry = path.lstat()
                kind = row["項目"]
                if kind not in KINDS:
                    raise ValueError(f"未知的項目類型：{kind}")
                if kind == "資料夾":
                    if not stat.S_ISDIR(entry.st_mode):
                        raise ValueError(f"資料夾類型不符：{path}")
                else:
                    if not stat.S_ISREG(entry.st_mode) or entry.st_size != int(row["位元組"]):
                        raise ValueError(f"檔案類型或大小不符：{path}")
                if row.get("檔案識別號") and int(row["檔案識別號"]) != entry.st_ino:
                    raise ValueError(f"檔案識別號不符：{path}")
                if kind in {"照片", "影片"}:
                    if paths[OLD].suffix != paths[NEW].suffix:
                        raise ValueError(f"副檔名改變：{path}")
                    totals["媒體"] += 1
                    totals["位元組"] += entry.st_size
                totals["項目"] += 1
            except (OSError, ValueError, TypeError) as error:
                raise ValueError(f"CSV 第 {rows.line_num} 行：{error}") from error
    if not totals["項目"]:
        raise ValueError("對照表是空的")
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["before", "after"])
    parser.add_argument("root", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        counts = verify(args.mode, args.root, args.manifest)
    except (OSError, csv.Error, ValueError) as error:
        sys.exit(str(error))
    print(f"核對通過　項目 {counts['項目']:,}　媒體 {counts['媒體']:,}　媒體位元組 {counts['位元組']:,}")
