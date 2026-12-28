#!/usr/bin/env python3
"""
Fetch live Goploraa destination metrics and audit existing Journal coverage.
Usage:
  python fetch_live_briefing_data.py --list-journal
  python fetch_live_briefing_data.py --slugs japan,bali,portugal --months 3,4,5
"""

import argparse
import json
import os
import re
import sys
import urllib.request

API_BASE = "https://goploraa.onrender.com/api"
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
JOURNAL_DIR = os.path.join(REPO_ROOT, "frontend", "content", "journal")


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "GoploraaJournalDesk/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


SUPPORTED_NON_EN = ["es", "de", "fr", "nl", "da", "fi", "no", "sv", "it", "ja", "ko", "zh", "is", "pt", "he", "ar"]


def list_journal():
    buckets = [("English (/journal)", JOURNAL_DIR)] + [
        (f"{loc.upper()} (/{loc}/journal)", os.path.join(JOURNAL_DIR, loc))
        for loc in SUPPORTED_NON_EN
    ]
    for label, sub in buckets:
        if not os.path.isdir(sub):
            continue
        files = sorted(f for f in os.listdir(sub) if f.endswith(".md") and not f.startswith("_"))
        if not files:
            continue
        print(f"=== Existing Goploraa Journal Briefings {label} ({len(files)}) ===")
        pillar_counts = {}
        for fname in files:
            fpath = os.path.join(sub, fname)
            with open(fpath, "r", encoding="utf-8") as fh:
                text = fh.read()
            slug = fname[:-3]
            pillar_m = re.search(r"^pillar:\s*(.+)$", text, re.M)
            title_m = re.search(r'^title:\s*"?(.+?)"?$', text, re.M)
            updated_m = re.search(r'^updatedAt:\s*"?(.+?)"?$', text, re.M)
            pillar = pillar_m.group(1).strip() if pillar_m else "unknown"
            title = title_m.group(1).strip() if title_m else slug
            updated = updated_m.group(1).strip() if updated_m else ""
            pillar_counts[pillar] = pillar_counts.get(pillar, 0) + 1
            print(f"- [{pillar}] {slug} (updated {updated}): {title}")
        print("Pillar Balance:", json.dumps(pillar_counts), "\n")


def list_all_destinations():
    data = fetch_json(f"{API_BASE}/destinations")
    dests = data if isinstance(data, list) else data.get("destinations", [])
    print(f"=== Available Goploraa Destinations ({len(dests)}) ===")
    for d in dests:
        print(
            f"- {d['slug']} | {d['name']} ({d['country_name']}) | "
            f"${round(d.get('budget_daily_usd', 0))}-${round(d.get('midrange_daily_usd', 0))}/day | "
            f"best:{d.get('best_months', [])}"
        )


def fetch_slugs(slugs, months):
    for slug in slugs:
        slug = slug.strip()
        if not slug:
            continue
        try:
            d = fetch_json(f"{API_BASE}/destinations/{slug}")
        except Exception as exc:
            print(f"ERROR fetching {slug}: {exc}")
            continue

        budgets = {b["tier"]: round(b["total_daily_usd"]) for b in d.get("budgets", [])}
        monthly = {}
        for m in d.get("monthly_metrics", []):
            if not months or m["month"] in months:
                monthly[m["month"]] = {
                    "verdict": m.get("verdict"),
                    "high_c": m.get("avg_high_c"),
                    "low_c": m.get("avg_low_c"),
                    "rain_mm": m.get("rainfall_mm"),
                    "crowd": m.get("crowd_score"),
                    "price_mult": m.get("price_multiplier"),
                }

        visas = {}
        for o in d.get("origin_profiles", []):
            visas[o["origin_slug"]] = {
                "visa": o.get("visa_type"),
                "fee_usd": round(o.get("visa_fee_usd", 0)),
                "hrs": o.get("flight_duration_hrs"),
                "flight_usd": f"${round(o.get('flight_min_usd', 0))}-${round(o.get('flight_max_usd', 0))}",
                "portal": o.get("visa_official_url"),
            }

        print(f"\n=== {slug}: {d.get('name')} ({d.get('country_name')}) ===")
        print(f"Region: {d.get('region')} | Ideal Days: {d.get('ideal_days_min')}-{d.get('ideal_days_max')} | Safety: {d.get('safety_score')}/10 | Family: {d.get('family_score')}/10")
        print(f"Best Months: {d.get('best_months')}")
        print(f"Daily Budgets (USD): {budgets}")
        print(f"7-Day Totals (USD): {{k: v * 7 for k, v in budgets.items()}} -> " + str({k: v * 7 for k, v in budgets.items()}))
        print(f"Hero Image: {d.get('hero_image_url')}")
        print(f"Monthly Metrics: {json.dumps(monthly)}")
        print(f"Origin Visas/Flights: {json.dumps(visas)}")


def main():
    parser = argparse.ArgumentParser(description="Goploraa Journal Desk live data helper")
    parser.add_argument("--list-journal", action="store_true", help="List existing Journal briefings and pillar balance")
    parser.add_argument("--list-destinations", action="store_true", help="List all live Goploraa destination slugs")
    parser.add_argument("--slugs", type=str, default="", help="Comma-separated destination slugs to fetch")
    parser.add_argument("--months", type=str, default="", help="Optional comma-separated month numbers (1-12)")
    args = parser.parse_args()

    if args.list_journal:
        list_journal()
    if args.list_destinations:
        list_all_destinations()
    if args.slugs:
        months = [int(x) for x in args.months.split(",") if x.strip().isdigit()] if args.months else []
        fetch_slugs(args.slugs.split(","), months)
    if not (args.list_journal or args.list_destinations or args.slugs):
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
