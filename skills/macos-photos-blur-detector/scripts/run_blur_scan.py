#!/usr/bin/env python3
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time


def parse_ym(s):
    parts = s.split("-")
    if len(parts) != 2:
        raise ValueError(f"Invalid YYYY-MM value: {s!r}")
    y, m = int(parts[0]), int(parts[1])
    if not (1 <= m <= 12):
        raise ValueError(f"Month out of range (1-12) in {s!r}")
    return y, m


def iter_months(start_ym, end_ym):
    y, m = start_ym
    ey, em = end_ym
    while (y, m) <= (ey, em):
        yield y, m
        m += 1
        if m > 12:
            m = 1
            y += 1


def main():
    parser = argparse.ArgumentParser(description="Month-by-month Vision blur scan for macOS Photos")
    parser.add_argument("--tier", type=int, choices=[1, 2, 3, 4], default=1, help="Blur threshold tier (1-4), v1 engine only")
    parser.add_argument("--engine", choices=["v1", "v2"], default="v1",
                        help="v1 = analyze_blur.swift tiers; v2 = analyze_blur_v2.swift B1-B5 rules")
    parser.add_argument("--start", required=True, help="Start month YYYY-MM")
    parser.add_argument("--end", required=True, help="End month YYYY-MM")
    parser.add_argument("--bin", required=True, help="Path to compiled analyze_blur (or analyze_blur_v2) binary")
    parser.add_argument("--out", required=True, help="Output JSON path")
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    export_js = os.path.join(script_dir, "export_month_unreviewed.js")

    all_hits = []
    per_month = []
    failed_months = []
    total_analyzed = 0
    t_start = time.time()

    def write_output():
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump({
                "engine": args.engine,
                "tier": args.tier if args.engine == "v1" else None,
                "totalAnalyzed": total_analyzed,
                "totalHits": len(all_hits),
                "perMonth": per_month,
                "failedMonths": failed_months,
                "hits": all_hits
            }, f, ensure_ascii=False)

    for yr, mo in iter_months(parse_ym(args.start), parse_ym(args.end)):
        ym = f"{yr}-{mo:02d}"
        work_dir = tempfile.mkdtemp(prefix=f"photos_blur_{yr}{mo:02d}_")
        tmp_dir = os.path.join(work_dir, "imgs")
        meta_path = os.path.join(work_dir, "meta.json")
        res_path = os.path.join(work_dir, "res.json")
        t0 = time.time()

        try:
            exp = subprocess.run(
                ["osascript", "-l", "JavaScript", export_js, str(yr), str(mo), tmp_dir, meta_path],
                capture_output=True, text=True, check=True
            )
            exp_info = json.loads(exp.stdout.strip())
            if exp_info.get("matched", 0) == 0:
                continue

            cmd = [args.bin, tmp_dir, meta_path, res_path]
            if args.engine == "v1":
                cmd.append(str(args.tier))
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            with open(res_path, "r", encoding="utf-8") as f:
                res = json.load(f)

            total_analyzed += res["analyzed"]
            hits = res["hits"]
            all_hits.extend(hits)
            elapsed = round(time.time() - t0, 1)
            per_month.append({"month": ym, "analyzed": res["analyzed"], "hits": len(hits), "sec": elapsed})
            print(f"{ym}: analyzed={res['analyzed']} hits={len(hits)} ({elapsed}s)", flush=True)
            write_output()
        except subprocess.CalledProcessError as e:
            stderr = (e.stderr or "").strip()
            msg = f"{e} | stderr: {stderr}" if stderr else str(e)
            print(f"{ym}: ERROR {msg}", flush=True)
            failed_months.append({"month": ym, "error": msg})
            write_output()
        except Exception as e:
            print(f"{ym}: ERROR {e}", flush=True)
            failed_months.append({"month": ym, "error": str(e)})
            write_output()
        finally:
            shutil.rmtree(work_dir, ignore_errors=True)

    label = f"tier={args.tier}" if args.engine == "v1" else "engine=v2"
    print(f"DONE! {label} analyzed={total_analyzed} hits={len(all_hits)} failed={len(failed_months)} elapsed={round(time.time()-t_start, 1)}s", flush=True)
    if failed_months:
        sys.exit(1)


if __name__ == "__main__":
    main()
