#!/usr/bin/env python3
"""
Wave Publish Time vs. IndexNow Time vs. First Crawl Time Logger for Goploraa Journal.
Tracks per-locale crawl velocity across Waves 1-4 (06:00, 10:00, 14:00, 17:00 UTC) and computes
72-hour indexing rates for the Rule 25 kill-switch (<70% -> 15/day, <50% -> 10/day).

Ledger path: F:\\BestPlaces\\Goplora\\Research\\journal_wave_crawl_log.jsonl

Usage:
  python log_wave_crawl.py --record-publish --wave 1 --url https://goploraa.com/ja/journal/... --indexnow-status 200
  python log_wave_crawl.py --record-crawl --url https://goploraa.com/ja/journal/... --crawl-utc 2026-12-24T07:12:00Z --indexed true
  python log_wave_crawl.py --summary
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

LOG_PATH = Path(r"F:\BestPlaces\Goplora\Research\journal_wave_crawl_log.jsonl")


def infer_locale_from_url(url: str) -> str:
    m = re.match(r"^https://goploraa\.com/([a-z]{2})/journal(?:/|$)", url.strip())
    return m.group(1) if m else "en"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def append_event(entry: dict) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def print_summary() -> None:
    if not LOG_PATH.is_file():
        print(f"No wave crawl entries logged yet at {LOG_PATH}.")
        return

    records = {}
    for line in LOG_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        url = row.get("url")
        if not url:
            continue
        cur = records.setdefault(
            url,
            {
                "url": url,
                "locale": row.get("locale") or infer_locale_from_url(url),
                "wave": row.get("wave"),
                "publish_utc": None,
                "indexnow_utc": None,
                "indexnow_status": None,
                "first_crawl_utc": None,
                "indexed": None,
            },
        )
        for k in ("wave", "publish_utc", "indexnow_utc", "indexnow_status", "first_crawl_utc", "indexed"):
            if row.get(k) is not None:
                cur[k] = row[k]

    by_locale: dict[str, list[dict]] = {}
    for rec in records.values():
        by_locale.setdefault(rec["locale"], []).append(rec)

    checked = [r for r in records.values() if r["indexed"] is not None]
    indexed_true = [r for r in checked if r["indexed"] is True]
    idx_pct = (len(indexed_true) / len(checked) * 100.0) if checked else None

    print(f"=== Goploraa Wave Crawl Velocity & Rule 25 Indexing Ledger ({len(records)} URLs tracked) ===")
    if idx_pct is not None:
        status = "OK (keep 20/day)"
        if idx_pct < 50:
            status = "KILL SWITCH: DROP TO 10/DAY"
        elif idx_pct < 70:
            status = "KILL SWITCH: DROP TO 15/DAY"
        print(f"72h Checked Indexing Rate: {len(indexed_true)}/{len(checked)} ({idx_pct:.1f}%) -> {status}")
    else:
        print("72h Checked Indexing Rate: Pending first GSC inspection update (--record-crawl).")

    for loc, items in sorted(by_locale.items()):
        crawl_mins = []
        for it in items:
            if it["indexnow_utc"] and it["first_crawl_utc"]:
                try:
                    t1 = datetime.strptime(it["indexnow_utc"], "%Y-%m-%dT%H:%M:%SZ")
                    t2 = datetime.strptime(it["first_crawl_utc"], "%Y-%m-%dT%H:%M:%SZ")
                    crawl_mins.append(max(0.0, (t2 - t1).total_seconds() / 60.0))
                except ValueError:
                    pass
        avg_str = f"{sum(crawl_mins)/len(crawl_mins):.1f}m" if crawl_mins else "pending"
        waves = sorted({str(it["wave"]) for it in items if it["wave"] is not None})
        print(f"- [{loc}] urls={len(items)} | waves={waves or ['n/a']} | avg_indexnow_to_crawl={avg_str}")


def main():
    parser = argparse.ArgumentParser(description="Log and summarize Goploraa Journal wave crawl telemetry.")
    parser.add_argument("--record-publish", action="store_true")
    parser.add_argument("--record-crawl", action="store_true")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--wave", type=int, choices=[1, 2, 3, 4], default=None)
    parser.add_argument("--url", default="")
    parser.add_argument("--publish-utc", default="")
    parser.add_argument("--indexnow-utc", default="")
    parser.add_argument("--indexnow-status", type=int, default=None)
    parser.add_argument("--crawl-utc", default="")
    parser.add_argument("--indexed", choices=["true", "false"], default=None)
    args = parser.parse_args()

    if args.record_publish and args.url:
        now = utc_now_iso()
        entry = {
            "event": "publish_and_indexnow",
            "url": args.url.strip(),
            "locale": infer_locale_from_url(args.url),
            "wave": args.wave,
            "publish_utc": args.publish_utc or now,
            "indexnow_utc": args.indexnow_utc or now,
            "indexnow_status": args.indexnow_status,
        }
        append_event(entry)
        print(f"Logged publish/IndexNow event for {entry['url']} (locale={entry['locale']}, wave={entry['wave']})")
    elif args.record_crawl and args.url:
        entry = {
            "event": "first_crawl",
            "url": args.url.strip(),
            "locale": infer_locale_from_url(args.url),
            "first_crawl_utc": args.crawl_utc or utc_now_iso(),
            "indexed": (args.indexed == "true") if args.indexed is not None else None,
        }
        append_event(entry)
        print(f"Logged crawl event for {entry['url']} (indexed={entry['indexed']})")
    else:
        print_summary()


if __name__ == "__main__":
    main()
