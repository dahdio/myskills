#!/usr/bin/env python3
"""
Permanent Live Production Smoke & Strict HTTP 404 Verification Runner (seo-indexing-skill Features 83-96).

Runs against https://goploraa.com after every production deploy (or in --daily mode during 7-day monitoring):
- 23 live canonical & HTTP 200 checks (static hubs, /from/[origin], /near/[city], localized journals)
- Live content & schema checks (Nepal cost, Boston Day 4, Dataset license, #data-license, rewritten & noindex journal)
- 24 strict HTTP 404 checks across all 12 dynamic route types using BOTH Googlebot/2.1 and normal Chrome UA
- Live sitemap.xml checks (HTTP 200, URL count floor >= 700, HTTPS canonical only, noindex exclusion)
- Live Open Graph PNG checks across EN, AR, JA journals + destination, cost, itinerary routes
- Author profile HTTP 200 checks (/authors/david-h, /authors/elena-r)

Usage:
  python live_smoke_check.py [--base https://goploraa.com] [--commit <sha>] [--deployment <dpl_id>] [--daily] [--save Research/smoke_runs/]
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request

UA_GOOGLEBOT = "Googlebot/2.1 (+http://www.google.com/bot.html)"
UA_NORMAL = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36"
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def fetch(base: str, path: str, ua: str = UA_NORMAL):
    url = base + path
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers), exc.read()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="https://goploraa.com")
    parser.add_argument("--commit", default="unknown")
    parser.add_argument("--deployment", default="unknown")
    parser.add_argument("--daily", action="store_true", help="Run fast daily monitoring sample")
    parser.add_argument("--save", default="", help="Optional directory to save JSON smoke log")
    args = parser.parse_args()

    base = args.base.rstrip("/")
    results = []
    failures = []

    def check(name: str, cond: bool, detail: str = ""):
        status = "PASS" if cond else "FAIL"
        results.append({"name": name, "status": status, "detail": detail})
        print(f"[{status}] {name}" + (f" :: {detail}" if detail else ""))
        if not cond:
            failures.append((name, detail))

    canonical_routes = (
        ["/", "/destinations", "/trip-cost-index", "/from/uk", "/near/new-york", "/ar/journal"]
        if args.daily
        else [
            "/", "/about", "/best-places", "/contact", "/cost", "/destinations",
            "/disclosure", "/explore", "/from", "/from/uk", "/from/india",
            "/itinerary", "/methodology", "/near", "/near/new-york", "/near/delhi",
            "/privacy", "/sitemap", "/terms", "/trip-cost-index",
            "/es/journal", "/ar/journal", "/ja/journal",
        ]
    )

    for route in canonical_routes:
        code, _, body = fetch(base, route)
        html = body.decode("utf-8", errors="replace")
        m = re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', html)
        found = m.group(1) if m else "MISSING"
        expected = f"{base}{route}" if route != "/" else base
        ok = code == 200 and (found == expected or (route == "/" and found in (base, base + "/")))
        check(f"Canonical {route}", ok, f"HTTP {code}, canonical={found}")

    # Content, cost, itinerary, author & dataset license checks
    code, _, body = fetch(base, "/destinations/nepal")
    html = body.decode("utf-8", errors="replace")
    check("Nepal cost clean ($165/day, no comfort65)", code == 200 and "$165" in html and "comfort65" not in html.lower(), f"HTTP {code}")

    code, _, body = fetch(base, "/itinerary/boston-5-days")
    html = body.decode("utf-8", errors="replace")
    vis_boston = re.sub(r"<[^>]+>", " ", re.sub(r"<script[\s\S]*?</script>", "", html))
    check("Boston Day 4 unique (Historic Salem Ferry)", code == 200 and "Historic Salem Ferry" in vis_boston and vis_boston.count("Stellwagen Bank") <= 4, f"HTTP {code}")

    for author_path in ("/authors/david-h", "/authors/elena-r"):
        code, _, _ = fetch(base, author_path)
        check(f"Author {author_path} HTTP 200", code == 200, f"HTTP {code}")

    if not args.daily:
        code, _, body = fetch(base, "/trip-cost-index")
        check("Trip Cost Index Dataset license JSON-LD", code == 200 and '"license":"https://goploraa.com/terms#data-license"' in body.decode("utf-8", errors="replace"), f"HTTP {code}")
        code, _, body = fetch(base, "/terms")
        check("Terms #data-license anchor", code == 200 and 'id="data-license"' in body.decode("utf-8", errors="replace"), f"HTTP {code}")
        code, _, body = fetch(base, "/journal/raising-the-cannons-filming-los-angeles-studio-tours-costs")
        h = body.decode("utf-8", errors="replace")
        check("Raising the Cannons indexable & rewritten", code == 200 and "When was Raising the Cannons filmed" in h and "noindex" not in h.split("</head>")[0], f"HTTP {code}")
        code, _, body = fetch(base, "/journal/49ers-chargers-levis-stadium-game-day-trip-costs-2027")
        check("Boilerplate spin-off has noindex", code == 200 and "noindex" in body.decode("utf-8", errors="replace").split("</head>")[0], f"HTTP {code}")

    # Strict HTTP 404 checks
    invalid_routes = (
        ["/destinations/does-not-exist-daily-check", "/itinerary/does-not-exist-daily-5-days", "/journal/does-not-exist-daily-check"]
        if args.daily
        else [
            "/destinations/does-not-exist-strict404-live",
            "/itinerary/does-not-exist-strict404-5-days",
            "/cost/does-not-exist-strict404-live",
            "/attractions/does-not-exist-strict404-live",
            "/things-to-do/does-not-exist-strict404-live",
            "/from/invalid-origin-strict404",
            "/from/uk/does-not-exist-strict404-live",
            "/near/invalid-city-strict404",
            "/best-places/invalid-month-strict404",
            "/journal/does-not-exist-strict404-live",
            "/es/journal/does-not-exist-strict404-live",
            "/compare/fake-a-vs-fake-b-strict404",
        ]
    )
    for route in invalid_routes:
        for ua_name, ua in (("Googlebot", UA_GOOGLEBOT), ("Normal", UA_NORMAL)):
            code, _, body = fetch(base, route, ua=ua)
            has_noindex = "noindex" in body.decode("utf-8", errors="replace")
            check(f"404 {route} ({ua_name})", code == 404 and has_noindex, f"HTTP {code}, noindex={has_noindex}")

    # Sitemap checks
    code, _, body = fetch(base, "/sitemap.xml")
    xml = body.decode("utf-8", errors="replace")
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    check("Sitemap HTTP 200 & floor >= 700", code == 200 and len(urls) >= 700, f"HTTP {code}, url_count={len(urls)}")
    check("Sitemap HTTPS canonical only", not any(u.startswith("http://") or "://www." in u for u in urls), "checked")
    check("Sitemap excludes boilerplate noindex", "49ers-chargers-levis-stadium-game-day-trip-costs-2027" not in xml, "checked")

    # OG image PNG checks
    og_routes = (
        ["/ar/journal/harry-potter-series-london-scotland-gulf-travel-budget-2027/opengraph-image", "/destinations/nepal/opengraph-image"]
        if args.daily
        else [
            "/journal/raising-the-cannons-filming-los-angeles-studio-tours-costs/opengraph-image",
            "/ar/journal/harry-potter-series-london-scotland-gulf-travel-budget-2027/opengraph-image",
            "/ja/journal/hari-potta-dorama-london-sukottorando-ryoko-yosan-2027/opengraph-image",
            "/destinations/nepal/opengraph-image",
            "/cost/nepal/opengraph-image",
            "/itinerary/boston-5-days/opengraph-image",
        ]
    )
    for route in og_routes:
        code, headers, body = fetch(base, route)
        ctype = headers.get("Content-Type") or headers.get("content-type") or ""
        is_png = body[:8] == PNG_SIG
        check(f"OG {route}", code == 200 and "image/png" in ctype and is_png, f"HTTP {code}, type={ctype}, bytes={len(body)}")

    summary = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "base": base,
        "commit": args.commit,
        "deployment_id": args.deployment,
        "mode": "daily" if args.daily else "full",
        "total_checks": len(results),
        "passed": len(results) - len(failures),
        "failed": len(failures),
        "sitemap_url_count": len(urls),
        "results": results,
    }

    if args.save:
        out_dir = Path(args.save)
        out_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")
        out_file = out_dir / f"smoke_{stamp}_{args.commit[:8]}.json"
        out_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"Saved smoke report to {out_file}")

    print(f"\nSUMMARY: {summary['passed']}/{summary['total_checks']} passed, {summary['failed']} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
