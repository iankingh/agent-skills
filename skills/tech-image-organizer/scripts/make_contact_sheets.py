#!/usr/bin/env python3
"""Generate numbered contact sheets from a shard JSON file for fast batch visual inspection.

Usage:
  python3 make_contact_sheets.py --target ~/Pictures/技術 --shard /path/to/shard_1.json --out /path/to/tmp_dir
"""

import argparse
import json
import math
import os
from PIL import Image, ImageDraw, ImageOps


def make_sheets(target: str, files: list[str], out_dir: str, cols: int = 4, rows: int = 4, thumb_w: int = 360, thumb_h: int = 360) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    per_sheet = cols * rows
    label_h = 34
    cell_w = thumb_w + 16
    cell_h = thumb_h + label_h + 16
    sheet_paths = []

    total_sheets = math.ceil(len(files) / per_sheet) if files else 0
    for s_idx in range(total_sheets):
        batch = files[s_idx * per_sheet : (s_idx + 1) * per_sheet]
        canvas = Image.new("RGB", (cols * cell_w + 16, rows * cell_h + 16), (245, 245, 245))
        draw = ImageDraw.Draw(canvas)

        for local_i, fname in enumerate(batch):
            global_i = s_idx * per_sheet + local_i + 1
            r = local_i // cols
            c = local_i % cols
            x0 = 16 + c * cell_w
            y0 = 16 + r * cell_h

            # Border box
            draw.rectangle([x0 - 2, y0 - 2, x0 + thumb_w + 2, y0 + thumb_h + label_h + 2], outline=(190, 190, 190), width=1)
            fpath = os.path.join(target, fname)
            try:
                with Image.open(fpath) as im:
                    im = ImageOps.exif_transpose(im).convert("RGB")
                    im.thumbnail((thumb_w, thumb_h))
                    px = x0 + (thumb_w - im.width) // 2
                    py = y0 + (thumb_h - im.height) // 2
                    canvas.paste(im, (px, py))
            except Exception as e:
                draw.text((x0 + 8, y0 + thumb_h // 2), f"ERR: {str(e)[:30]}", fill=(200, 0, 0))

            # Index + truncated filename label
            short_name = fname if len(fname) <= 36 else fname[:22] + "..." + fname[-11:]
            draw.rectangle([x0, y0 + thumb_h, x0 + thumb_w, y0 + thumb_h + label_h], fill=(30, 30, 30))
            draw.text((x0 + 6, y0 + thumb_h + 9), f"#{global_i:03d} {short_name}", fill=(255, 255, 255))

        out_path = os.path.join(out_dir, f"sheet_{s_idx + 1:02d}.jpg")
        canvas.save(out_path, "JPEG", quality=85)
        sheet_paths.append(out_path)
    return sheet_paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Create numbered contact sheets for batch image review.")
    parser.add_argument("--target", default=os.path.expanduser("~/Pictures/技術"), help="Target image directory")
    parser.add_argument("--shard", required=True, help="Path to shard_N.json")
    parser.add_argument("--out", required=True, help="Temporary output directory for contact sheets")
    parser.add_argument("--cols", type=int, default=4)
    parser.add_argument("--rows", type=int, default=4)
    args = parser.parse_args()
    target = os.path.expanduser(args.target)
    shard = os.path.expanduser(args.shard)
    out_dir = os.path.expanduser(args.out)

    with open(shard, encoding="utf-8") as f:
        files = json.load(f)

    sheets = make_sheets(target, files, out_dir, cols=args.cols, rows=args.rows)
    print(json.dumps({"total_images": len(files), "sheets_created": len(sheets), "sheets": sheets}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
