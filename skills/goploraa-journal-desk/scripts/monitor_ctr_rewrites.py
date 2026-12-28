#!/usr/bin/env python3
"""
v3.3 Post-Publish GSC CTR Monitor & Rewrite Queue (Rules 34 & 40)
for Goploraa Journal Desk & Itinerary Pages.

Implements:
  - Rule 34 (Journal 7-to-14-Day CTR Loop):
      Flags published `/journal/` URLs with impressions >= 20 AND CTR < 1.0%
      (priority: position 4.0 to 8.5), capped at bottom 20% for `seoTitle`-only rewrites.
  - Rule 40 (Weekly Itinerary CTR Learning Loop):
      Flags published `/itinerary/` URLs with impressions >= 20, position 4.0 to 10.0,
      AND CTR < 2.0% for answer-first `seoTitle` + verdict-first meta rewrites using ONLY
      live Goploraa API costs (never changing slug or canonical).

Usage:
  python monitor_ctr_rewrites.py --gsc-csv path/to/gsc_pages.csv --mode all
  python monitor_ctr_rewrites.py --gsc-csv path/to/gsc_pages.csv --mode itinerary
  python monitor_ctr_rewrites.py --log-rewrite --url https://goploraa.com/itinerary/bolivia-3-days --old-title "..." --new-title "..." --before-ctr 0.0 --before-imp 122 --before-pos 8.3
  python monitor_ctr_rewrites.py --summary
"""

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

DEFAULT_LOG = Path(r"F:\BestPlaces\Goplora\Research\ctr_rewrite_log.jsonl")
MIN_IMPRESSIONS = 20
JOURNAL_MAX_CTR_PCT = 1.0
ITINERARY_MAX_CTR_PCT = 2.0
MAX_REWRITE_SHARE = 0.20


def parse_pct(val: str) -> float:
    s = str(val or "0").strip().replace("%", "")
    try:
        num = float(s)
        return num * 100.0 if ("%" not in str(val) and 0 < num <= 1.0) else num
    except ValueError:
        return 0.0


def load_gsc_rows(csv_path: Path, path_fragment: str):
    rows = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for r in reader:
            url = (r.get("Top pages") or r.get("Page") or r.get("url") or "").strip()
            if path_fragment not in url:
                continue
            imp = int(float(r.get("Impressions") or r.get("impressions") or 0))
            clicks = int(float(r.get("Clicks") or r.get("clicks") or 0))
            ctr = parse_pct(r.get("CTR") or r.get("ctr") or (clicks / imp if imp else 0))
            pos = float(r.get("Position") or r.get("position") or 99.0)
            rows.append({
                "url": url,
                "impressions": imp,
                "clicks": clicks,
                "ctr_pct": round(ctr, 2),
                "position": round(pos, 1),
            })
    return rows


def inspect_journal_gsc(csv_path: Path):
    rows = load_gsc_rows(csv_path, "/journal/")
    eligible = [r for r in rows if r["impressions"] >= MIN_IMPRESSIONS and r["ctr_pct"] < JOURNAL_MAX_CTR_PCT]
    eligible.sort(key=lambda r: (0 if 4.0 <= r["position"] <= 8.5 else 1, r["ctr_pct"], -r["impressions"]))
    cap = max(1, int(len(rows) * MAX_REWRITE_SHARE)) if rows else 0
    queue = eligible[:cap]

    print(f"=== GOPLORAA RULE 34 JOURNAL GSC CTR MONITOR ({len(rows)} Journal URLs in export) ===")
    print(f"Underperforming (imp >= {MIN_IMPRESSIONS}, CTR < {JOURNAL_MAX_CTR_PCT}%): {len(eligible)} | Bottom-20% Cap: {cap}\n")
    for idx, q in enumerate(queue, 1):
        prio = "HIGH-LEVERAGE (Pos 4-8.5)" if 4.0 <= q["position"] <= 8.5 else "MONITOR"
        print(f"  #{idx:02d} [{prio}] CTR={q['ctr_pct']}% | Imp={q['impressions']} | Pos={q['position']} | {q['url']}")
    if not queue:
        print("  No Journal URLs meet rewrite criteria yet (keep monitoring at 7-14 days).")


def inspect_itinerary_gsc(csv_path: Path):
    rows = load_gsc_rows(csv_path, "/itinerary/")
    eligible = [
        r for r in rows
        if r["impressions"] >= MIN_IMPRESSIONS
        and 4.0 <= r["position"] <= 10.0
        and r["ctr_pct"] < ITINERARY_MAX_CTR_PCT
    ]
    eligible.sort(key=lambda r: (-r["impressions"], r["ctr_pct"], r["position"]))

    print(f"\n=== GOPLORAA RULE 40 WEEKLY ITINERARY CTR LEARNING LOOP ({len(rows)} Itinerary URLs in export) ===")
    print(f"Page-1 CTR Leaks (imp >= {MIN_IMPRESSIONS}, pos 4.0-10.0, CTR < {ITINERARY_MAX_CTR_PCT}%): {len(eligible)}\n")
    for idx, q in enumerate(eligible, 1):
        print(
            f"  #{idx:02d} [REWRITE TITLE+META] CTR={q['ctr_pct']}% | Imp={q['impressions']} | "
            f"Pos={q['position']} | {q['url']}"
        )
    if not eligible:
        print("  No Itinerary URLs meet Rule 40 rewrite criteria (all Page-1 itineraries >= 2% CTR or < 20 imp).")


def log_rewrite(args):
    DEFAULT_LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "url": args.url,
        "page_type": "itinerary" if "/itinerary/" in args.url else "journal",
        "old_seoTitle": args.old_title,
        "new_seoTitle": args.new_title,
        "before_ctr_pct": args.before_ctr,
        "before_impressions": args.before_imp,
        "before_position": args.before_pos,
        "slug_unchanged": True,
        "recheck_after_days": 7,
    }
    with DEFAULT_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"Logged CTR seoTitle rewrite for {args.url} -> {DEFAULT_LOG}")


def show_summary():
    if not DEFAULT_LOG.is_file():
        print("No CTR seoTitle rewrites logged yet (awaiting 7-14 day GSC impressions data).")
        return
    entries = [json.loads(l) for l in DEFAULT_LOG.read_text(encoding="utf-8").splitlines() if l.strip()]
    print(f"=== GOPLORAA v3.3 CTR REWRITE LOG ({len(entries)} rewrite(s)) ===")
    for e in entries[-20:]:
        kind = e.get("page_type", "journal").upper()
        print(f"  - {e['timestamp_utc'][:10]} [{kind}] | {e['url']} | before CTR={e['before_ctr_pct']}% (pos {e['before_position']}) -> '{e['new_seoTitle']}'")


def main():
    parser = argparse.ArgumentParser(description="Goploraa v3.3 GSC CTR Rewrite Monitor (Rules 34 & 40)")
    parser.add_argument("--gsc-csv", default="", help="Path to GSC Pages CSV export")
    parser.add_argument("--mode", choices=["journal", "itinerary", "all"], default="all")
    parser.add_argument("--log-rewrite", action="store_true", help="Log a completed seoTitle rewrite")
    parser.add_argument("--url", default="")
    parser.add_argument("--old-title", default="")
    parser.add_argument("--new-title", default="")
    parser.add_argument("--before-ctr", type=float, default=0.0)
    parser.add_argument("--before-imp", type=int, default=0)
    parser.add_argument("--before-pos", type=float, default=0.0)
    parser.add_argument("--summary", action="store_true", help="Print logged CTR rewrites")
    args = parser.parse_args()

    if args.gsc_csv:
        p = Path(args.gsc_csv)
        if args.mode in ("journal", "all"):
            inspect_journal_gsc(p)
        if args.mode in ("itinerary", "all"):
            inspect_itinerary_gsc(p)
    elif args.log_rewrite:
        if not (args.url and args.new_title):
            print("ERROR: --log-rewrite requires --url and --new-title")
            sys.exit(1)
        log_rewrite(args)
    else:
        show_summary()


if __name__ == "__main__":
    main()
