#!/usr/bin/env python3
"""
Ping IndexNow (Bing, Yandex, ChatGPT Search ecosystem) for newly published or updated Goploraa URLs.
Supports:
  --with-siblings  Auto-expand each Journal URL into its full reciprocal translationGroup (including EN).
  --wave <1|2|3|4> Log publish time vs. IndexNow time per locale into journal_wave_crawl_log.jsonl.
  --publish-utc    Optional ISO UTC publish timestamp (defaults to now).

Usage:
  python ping_indexnow.py --with-siblings --wave 1 https://goploraa.com/de/journal/slug ...
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import urllib.request

INDEXNOW_KEY = "goploraa2026indexnow8f4c9a1e3b7d"
HOST = "goploraa.com"
JOURNAL_ROOT = Path(r"F:\BestPlaces\Goplora\frontend\content\journal")
CRAWL_LOG_PATH = Path(r"F:\BestPlaces\Goplora\Research\journal_wave_crawl_log.jsonl")


def infer_locale(url: str) -> str:
    m = re.match(r"^https://goploraa\.com/([a-z]{2})/journal(?:/|$)", url.strip())
    return m.group(1) if m else "en"


def load_translation_groups():
    url_to_group = {}
    group_to_urls = {}
    if not JOURNAL_ROOT.exists():
        return url_to_group, group_to_urls

    files = list(JOURNAL_ROOT.glob("*.md")) + list(JOURNAL_ROOT.glob("*/*.md"))
    for fp in files:
        if fp.name.startswith("_"):
            continue
        raw = fp.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")
        if not raw.startswith("---\n") or "\n---\n" not in raw[4:]:
            continue
        fm = raw[4 : raw.index("\n---\n", 4)]
        lang_m = re.search(r"^lang:\s*([^\n]+)$", fm, re.M)
        grp_m = re.search(r"^translationGroup:\s*([^\n]+)$", fm, re.M)
        lang = (lang_m.group(1).strip().strip('"').strip("'") if lang_m else "en").lower()
        grp = grp_m.group(1).strip().strip('"').strip("'") if grp_m else ""
        slug = fp.stem
        rel = f"/journal/{slug}" if lang == "en" else f"/{lang}/journal/{slug}"
        full = f"https://{HOST}{rel}"
        if grp:
            url_to_group[full] = grp
            group_to_urls.setdefault(grp, []).append(full)
    return url_to_group, group_to_urls


def parse_args(argv):
    with_siblings = False
    wave = None
    publish_utc = ""
    raw_urls = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--with-siblings":
            with_siblings = True
        elif a == "--wave" and i + 1 < len(argv):
            wave = int(argv[i + 1])
            i += 1
        elif a == "--publish-utc" and i + 1 < len(argv):
            publish_utc = argv[i + 1].strip()
            i += 1
        elif a.strip().startswith(f"https://{HOST}/"):
            raw_urls.append(a.strip().rstrip("/"))
        i += 1
    return with_siblings, wave, publish_utc, raw_urls


def main():
    with_siblings, wave, publish_utc, raw_urls = parse_args(sys.argv[1:])
    if not raw_urls:
        print("Usage: python ping_indexnow.py [--with-siblings] [--wave 1|2|3|4] https://goploraa.com/journal/...")
        sys.exit(1)

    ordered = []
    seen = set()

    def add_url(u: str):
        if u not in seen:
            seen.add(u)
            ordered.append(u)

    url_to_group, group_to_urls = load_translation_groups() if with_siblings else ({}, {})

    for u in raw_urls:
        add_url(u)
        if with_siblings and u in url_to_group:
            grp = url_to_group[u]
            for sib in sorted(group_to_urls.get(grp, [])):
                add_url(sib)

    payload = json.dumps(
        {
            "host": HOST,
            "key": INDEXNOW_KEY,
            "keyLocation": f"https://{HOST}/{INDEXNOW_KEY}.txt",
            "urlList": ordered,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=payload,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "GoploraaIndexBot/2.1",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            print(f"IndexNow HTTP {resp.status} for {len(ordered)} URL(s): {body or 'OK'}")
            CRAWL_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
            with CRAWL_LOG_PATH.open("a", encoding="utf-8") as fh:
                for u in ordered:
                    print(f"  - {u}")
                    fh.write(
                        json.dumps(
                            {
                                "event": "publish_and_indexnow",
                                "url": u,
                                "locale": infer_locale(u),
                                "wave": wave,
                                "publish_utc": publish_utc or now_utc,
                                "indexnow_utc": now_utc,
                                "indexnow_status": resp.status,
                            },
                            ensure_ascii=False,
                        )
                        + "\n"
                    )
    except Exception as exc:
        print(f"IndexNow ERROR: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
