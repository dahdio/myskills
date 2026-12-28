#!/usr/bin/env python3
"""
Feature 4: Expiry Debt Gate & Automated Refresh / Noindex Resolver for Goploraa Journal Desk.

Before drafting any new drop, counts all posts that are already expired OR expiring
within the next 72 hours (reviewAfter <= today + 3 days) and not yet marked noindex: true.

If Expiry Debt > 30 (MAX_EXPIRED_POSTS_CAP):
  - Blocks a full 20-post drop (allows max 9 evergreen posts ONLY after debt warning,
    or requires resolving debt first via --apply).
  - Classifies each expiring post as:
      * EPHEMERAL (single-day storm/Christmas Eve checklists, completed single-match recaps,
        expired weather alerts) -> sets `noindex: true` on --apply.
      * EVERGREEN (filming locations, 2027 trip costs, best-time guides, road trips,
        ongoing fixture/venue guides) -> refreshes `updatedAt` to today and extends
        `reviewAfter` by +90 days on --apply.

Usage:
  python resolve_expiry_debt.py --journal-dir F:\\BestPlaces\\Goplora\\frontend\\content\\journal
  python resolve_expiry_debt.py --journal-dir F:\\BestPlaces\\Goplora-trend-expansion\\frontend\\content\\journal --apply
"""

import argparse
from datetime import date, timedelta
from pathlib import Path
import re
import sys

EXPIRY_DEBT_CAP = 30
WINDOW_DAYS = 3  # 72-hour lookahead

EVERGREEN_SLUG_SIGNALS = (
    "filming-locations",
    "public-places",
    "road-trip-cost",
    "spain-vs-california",
    "hohenwerfen",
    "tabernas-sad-hill",
    "lieux-tournage",
    "sergio-leone",
    "viaje-costes",
    "best-time-",
    "game-day-trip-costs",
    "playoff-travel",
    "playoff-california-costs",
    "rematch-sofi",
    "trip-costs-2027",
    "trip-cost-2027",
    "travel-guide-costs-2027",
    "san-siro",
    "olimpico-roma",
    "supercoppa",
    "supercopa",
    "supercoupe",
    "supertaca",
    "allianz-arena",
    "manzai",
    "comedy-trip",
    "namba-hotel",
    "m1-grand-prix-2027",
    "m1-2026-osaka",
    "studio-tours",
    "hometown-san-diego",
    "fiesta-bowl",
    "nfl-reise",
    "viaje-nfl",
    "voyage-nfl",
    "kanto-yuki-season-2027",
    "kanto-yuki-travel-changes",
    "netflix-raising-the-cannons",
    "netflix-san-diego",
    "netflix-uk-california",
)

EPHEMERAL_SLUG_SIGNALS = (
    "christmas-storm",
    "christmas-eve",
    "christmas-day-weather",
    "christmas-week-",
    "christmas-2026-",
    "after-christmas-2026-storm",
    "northeast-storm",
    "northeast-corridor",
    "northeast-travel",
    "northeast-weather",
    "i95-christmas",
    "nj-state",
    "new-jersey-christmas",
    "new-york-christmas",
    "newark-jfk-christmas",
    "boston-christmas",
    "boston-vs-new-york-christmas",
    "philadelphia-christmas",
    "minneapolis-christmas",
    "minneapolis-chicago-christmas",
    "ohio-christmas",
    "texas-vs-florida-christmas",
    "uk-christmas-2026-flights",
    "noaa-nws-christmas",
    "winter-storm-watch",
    "winter-weather-holiday",
    "last-minute-christmas",
    "weihnachten-2026-",
    "navidad-2026-texas",
    "tormenta-navidad-2026",
    "noel-2026-texas",
    "tempete-noel-2026",
    "kanto-snow-tokyo",
    "kanto-yuki-road-rail",
    "kanto-yuki-tokyo-rail",
    "schnee-kanto-",
    "nieve-kanto-",
    "neige-kanto-",
    "schneefall-oesterreich-warnstufe-rot",
    "cuba-sicurezza-viaggi",
)


def classify_expiring_post(slug: str, fm: str) -> str:
    s = slug.lower()
    if any(tok in s for tok in EPHEMERAL_SLUG_SIGNALS):
        return "EPHEMERAL"
    if any(tok in s for tok in EVERGREEN_SLUG_SIGNALS):
        return "EVERGREEN"
    if re.search(r"^sensitiveTopic:\s*true", fm, re.M | re.I) and "clint-eastwood" not in s:
        return "EPHEMERAL"
    if re.search(r"^ymylCategory:\s*\"?(health|safety)\"?", fm, re.M | re.I):
        return "EPHEMERAL"
    return "EVERGREEN"


def set_or_insert_fm(text: str, key: str, value: str) -> str:
    end_idx = text.index("\n---\n", 4)
    fm = text[4:end_idx]
    rest = text[end_idx:]
    pat = re.compile(rf"^{key}:\s*.*$", re.M)
    if pat.search(fm):
        fm = pat.sub(f"{key}: {value}", fm, count=1)
    else:
        fm = fm.rstrip("\n") + f"\n{key}: {value}"
    return "---\n" + fm + rest


def main():
    parser = argparse.ArgumentParser(description="Goploraa Journal Expiry Debt Gate & Resolver")
    parser.add_argument(
        "--journal-dir",
        default=r"F:\BestPlaces\Goplora\frontend\content\journal",
        help="Path to frontend/content/journal directory",
    )
    parser.add_argument("--today", default="", help="Override today's date (YYYY-MM-DD)")
    parser.add_argument("--apply", action="store_true", help="Apply refresh (+90d evergreen) and noindex: true (ephemeral)")
    args = parser.parse_args()

    today = date.fromisoformat(args.today) if args.today else date.today()
    cutoff = today + timedelta(days=WINDOW_DAYS)
    new_evergreen_review = (today + timedelta(days=90)).isoformat()

    root = Path(args.journal_dir)
    if not root.is_dir():
        print(f"ERROR: Journal dir not found: {root}")
        sys.exit(1)

    expired_already = []
    expiring_72h = []
    already_noindexed = 0
    total_posts = 0

    for md in sorted(root.rglob("*.md")):
        if md.name.startswith("_"):
            continue
        total_posts += 1
        raw = md.read_text(encoding="utf-8").replace("\r\n", "\n")
        if not raw.startswith("---\n") or "\n---\n" not in raw[4:]:
            continue
        end_idx = raw.index("\n---\n", 4)
        fm = raw[4:end_idx]
        if re.search(r"^noindex:\s*true\b", fm, re.M | re.I):
            already_noindexed += 1
            continue
        m = re.search(r'^reviewAfter:\s*"?(\d{4}-\d{2}-\d{2})"?', fm, re.M)
        if not m:
            continue
        rev_dt = date.fromisoformat(m.group(1))
        slug = md.stem
        rel = md.relative_to(root).as_posix()
        bucket = classify_expiring_post(slug, fm)
        rec = {"path": md, "rel": rel, "slug": slug, "reviewAfter": rev_dt.isoformat(), "class": bucket}
        if rev_dt < today:
            expired_already.append(rec)
        elif rev_dt <= cutoff:
            expiring_72h.append(rec)

    debt_items = expired_already + expiring_72h
    debt_count = len(debt_items)
    eph_items = [x for x in debt_items if x["class"] == "EPHEMERAL"]
    evg_items = [x for x in debt_items if x["class"] == "EVERGREEN"]

    print("===================================================================")
    print("  GOPLORAA EXPIRY DEBT GATE (FEATURE 4: 72-HOUR DEBT AUDIT)        ")
    print("===================================================================")
    print(f"Journal Dir:         {root}")
    print(f"Today / 72h Cutoff:  {today.isoformat()} -> {cutoff.isoformat()}")
    print(f"Total Posts Audited: {total_posts} (already noindex: {already_noindexed})")
    print(f"Already Expired:     {len(expired_already)}")
    print(f"Expiring <= 72h:     {len(expiring_72h)}")
    print(f"TOTAL EXPIRY DEBT:   {debt_count} / {EXPIRY_DEBT_CAP} cap")
    print(f"  -> Ephemeral (set noindex: true):            {len(eph_items)}")
    print(f"  -> Evergreen (refresh reviewAfter +90d):     {len(evg_items)}")

    if args.apply and debt_items:
        for item in eph_items:
            raw = item["path"].read_text(encoding="utf-8").replace("\r\n", "\n")
            updated = set_or_insert_fm(raw, "noindex", "true")
            updated = set_or_insert_fm(updated, "lifespanClass", '"ephemeral"')
            item["path"].write_text(updated, encoding="utf-8")
        for item in evg_items:
            raw = item["path"].read_text(encoding="utf-8").replace("\r\n", "\n")
            updated = set_or_insert_fm(raw, "updatedAt", f'"{today.isoformat()}"')
            updated = set_or_insert_fm(updated, "reviewAfter", f'"{new_evergreen_review}"')
            updated = set_or_insert_fm(updated, "lifespanClass", '"evergreen"')
            item["path"].write_text(updated, encoding="utf-8")
        print("\nAPPLIED EXPIRY DEBT RESOLUTION:")
        print(f"  - Marked {len(eph_items)} ephemeral posts with `noindex: true`")
        print(f"  - Refreshed {len(evg_items)} evergreen posts to `reviewAfter: {new_evergreen_review}`")
        print("  - Remaining 72h Expiry Debt: 0 / 30 -> GATE CLEARED FOR NEW DROP")
        sys.exit(0)

    if debt_count > EXPIRY_DEBT_CAP:
        print(
            f"\nGATE STATUS: BLOCKED ({debt_count} > {EXPIRY_DEBT_CAP} cap). "
            "Run with --apply to resolve expiry debt first, or cap new drop to max 9 evergreen posts."
        )
        sys.exit(2)

    print("\nGATE STATUS: CLEAR (Expiry debt within cap; full flexible drop allowed)")
    sys.exit(0)


if __name__ == "__main__":
    main()
