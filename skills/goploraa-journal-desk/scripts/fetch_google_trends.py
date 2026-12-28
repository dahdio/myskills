#!/usr/bin/env python3
"""
Trend-First Selection + Global Trend Expansion Engine for Goploraa Journal Desk.

Scans live Google Trends Trending Now in strict country-tier order:
  1. Tier 1: ALL 29 countries (Core 20 + High-Income Additions 9)
  2. Tier 2: ALL 51 countries
  3. Tier 3: 80%+ priority coverage (72 countries)

Global Trend Expansion Rule:
  - Triggers when the same normalized entity/phrase is:
      (a) Active in >= 3 Tier 1 countries, OR
      (b) Combined volume across geos > 500,000 (500K+), OR
      (c) Rank #1 in any Tier 1 country at >= 100,000 (100K+).
  - Merges ALL windows (4h, 24h, 48h, 7d) and ALL geos into ONE Global Trend
    with ONE combined Trend Proof block.
  - Expands to MAX 5 localized posts per drop (MAX 10 per day across AM + PM),
    each with distinct origin, language, currency, departure airports, live cards,
    and travel angle (zero duplicates).
  - Counts as 1 trend for ranking, while each localized slot counts toward the
    20-post drop quota (e.g., Ranks #1-5 = Cluster A). Remaining Active geos/languages
    roll forward to the next run.

Usage:
  python fetch_google_trends.py --test-global-expansion
  python fetch_google_trends.py --tier 1 --top-per-geo 20
  python fetch_google_trends.py --all-tiers --top-per-geo 20 --pool-out pool.json
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ENV_PATH = Path(r"F:\BestPlaces\Goplora\backend\.env")
CACHE_DIR = Path(r"F:\BestPlaces\Goplora\Research\.trends_cache")
CACHE_TTL_SECONDS = 900  # 15-minute polite cache to avoid HTTP 429 bursts
TIERS_PATH = Path(
    r"F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\references\country_tiers.json"
)

GLOBAL_TREND_MAX_PER_DROP = 5
GLOBAL_TREND_MAX_PER_DAY = 10

# Multilingual keywords signaling a strong, honest Goploraa travel/tourism bridge
TRAVEL_SIGNAL_PATTERNS = [
    r"\b(flight|flights|airline|airlines|airport|flughafen|aeropuerto|aeroporto|aeroport|luchthaven|boeing|airbus|emirates|lufthansa|ryanair|qantas|qantaslink|delta|united|train|rail|bahn|sncf|eurostar|cruise|ferry|strike|streik|grève|huelga|sciopero)\b",
    r"\b(visa|passport|etias|eta|oci|mdac|border|immigration|customs|schengen|tourist tax|hotel tax|hotelsteuer|vliegbelasting|tassa di soggiorno|tasa turística|yen|currency|exchange rate|forex)\b",
    r"\b(beach|strand|playa|plage|spiaggia|island|insel|isla|ski|skigebiet|alps|alpen|mountain|national park|park|weather|wetter|storm|sturm|hurricane|typhoon|volcano|earthquake|flood|snow|schnee|avalanche|alud|stratospheric|heatwave|monsoon|moon|supermoon|supermond|vollmond|eclipse|aurora|northern lights)\b",
    r"\b(outbreak|salmonella|dengue|norovirus|mers|coronavirus|virus|travel advisory|warning|evacuation)\b",
    r"\b(clint eastwood|filming location|movie|film|movies|zelda|festival|carnival|christmas|weihnachten|weihnachtswunder|navidad|noel|easter|eid|ramadan|lottery|gordo|olympics|world cup|f1|formula 1|grand prix|super cup|al-ahli|al-nassr|stadium|concert|tour|museum|hotel|resort|castle|vienna|wien|carinthia|styria|tyrol|gurk|gabersdorf|oberösterreich|california|florida|hawaii|tokyo|kyoto|dubai|bali|thailand|vietnam|italy|spain|greece|portugal|japan)\b",
]
TRAVEL_RE = re.compile("|".join(TRAVEL_SIGNAL_PATTERNS), re.I)

SENSITIVE_DEATH_DISASTER_RE = re.compile(
    r"\b(clint eastwood|death|dies|died|passed away|funeral|tribute|avalanche|alud|earthquake|tsunami|outbreak|salmonella|mers|virus|deadly storm|hurricane|plane crash)\b",
    re.I,
)

# Explicit kill patterns for pure non-travel noise
NON_TRAVEL_KILL_PATTERNS = [
    (r"\b(supreme court|senate|congress|parliament|boebert|trump accounts)\b", "Domestic politics/law without direct travel impact"),
    (r"\b(stock market|dividend|schd|nvidia investment|pce report|irs tax|irs refundable|social security|goldpreis|schulden|wirtschaft)\b", "Personal finance/markets without direct travel cost tie-in"),
    (r"\b(fahndung|manhunt|murder|homicide|arrested|lawsuit|data theft|downdetector)\b", "Crime/tech outage with no travel decision angle"),
    (r"\b(nato|military strike|missile)\b", "Geopolitics without verified official travel advisory"),
    (r"\b(stasera in tv|tv lineup|standings|box score|injury report|qb future|confirmed lineups)\b", "TV listing or routine sports score with no travel decision angle"),
]
KILL_RULES = [(re.compile(p, re.I), reason) for p, reason in NON_TRAVEL_KILL_PATTERNS]

WINDOW_RECENCY_BONUS = {
    4: 2.5,
    24: 1.6,
    48: 1.2,
    168: 1.0,
}

# Geo -> Locale / Origin / Currency / Airports defaults for distinct Global Trend localized angles
GEO_LOCALIZATION_PROFILE = {
    "US": {"lang": "en", "currency": "USD", "airports": "LAX, SFO, JFK", "origin": "US readers"},
    "GB": {"lang": "en", "currency": "GBP", "airports": "LHR, LGW, MAN", "origin": "UK readers"},
    "CA": {"lang": "en", "currency": "CAD", "airports": "YYZ, YVR, YUL", "origin": "Canada readers"},
    "AU": {"lang": "en", "currency": "AUD", "airports": "SYD, MEL, BNE", "origin": "Australia readers"},
    "NZ": {"lang": "en", "currency": "NZD", "airports": "AKL, WLG, CHC", "origin": "New Zealand readers"},
    "AT": {"lang": "de", "currency": "EUR", "airports": "VIE, SZG, MUC", "origin": "Austria & Germany readers"},
    "DE": {"lang": "de", "currency": "EUR", "airports": "FRA, MUC, VIE", "origin": "Germany & Austria readers"},
    "CH": {"lang": "de", "currency": "CHF", "airports": "ZRH, GVA, BSL", "origin": "Switzerland readers"},
    "ES": {"lang": "es", "currency": "EUR", "airports": "MAD, BCN, AGP", "origin": "Spain readers"},
    "FR": {"lang": "fr", "currency": "EUR", "airports": "CDG, ORY, BRU, GVA", "origin": "France, Belgium & Geneva readers"},
    "BE": {"lang": "fr", "currency": "EUR", "airports": "BRU, CRL", "origin": "Belgium readers"},
    "IT": {"lang": "it", "currency": "EUR", "airports": "MXP, FCO, VCE", "origin": "Italy readers"},
    "NL": {"lang": "nl", "currency": "EUR", "airports": "AMS, EIN, RTM", "origin": "Netherlands & Belgium readers"},
    "PT": {"lang": "pt", "currency": "EUR", "airports": "LIS, OPO, GRU", "origin": "Portugal & Brazil readers"},
    "JP": {"lang": "ja", "currency": "JPY", "airports": "HND, NRT, KIX", "origin": "Japan readers"},
    "KR": {"lang": "ko", "currency": "KRW", "airports": "ICN, GMP", "origin": "South Korea readers"},
    "HK": {"lang": "zh", "currency": "HKD", "airports": "HKG", "origin": "Hong Kong readers"},
    "SG": {"lang": "en", "currency": "SGD", "airports": "SIN", "origin": "Singapore readers"},
    "AE": {"lang": "ar", "currency": "AED", "airports": "DXB, AUH, RUH, DOH", "origin": "UAE, Saudi & Qatar readers"},
    "SA": {"lang": "ar", "currency": "SAR", "airports": "RUH, JED, DMM", "origin": "Saudi Arabia & Gulf readers"},
    "QA": {"lang": "ar", "currency": "QAR", "airports": "DOH, DXB, RUH", "origin": "Qatar & Gulf readers"},
    "IL": {"lang": "he", "currency": "ILS", "airports": "TLV", "origin": "Israel readers"},
    "SE": {"lang": "sv", "currency": "SEK", "airports": "ARN, GOT", "origin": "Sweden readers"},
    "DK": {"lang": "da", "currency": "DKK", "airports": "CPH, BLL", "origin": "Denmark readers"},
    "NO": {"lang": "no", "currency": "NOK", "airports": "OSL, BGO", "origin": "Norway readers"},
    "FI": {"lang": "fi", "currency": "EUR", "airports": "HEL", "origin": "Finland readers"},
    "IS": {"lang": "is", "currency": "ISK", "airports": "KEF", "origin": "Iceland readers"},
}

# Reference distinct travel-angle blueprints for major Global Trends (zero duplicate angles)
GLOBAL_ANGLE_BLUEPRINTS = {
    "clint-eastwood": {
        "pillar": "culture-film-sport",
        "primary_tag": "Trending Now",
        "sensitive": True,
        "review_after_hours": 72,
        "angles_by_lang": {
            "en": {
                "geo_pref": "US",
                "origin": "US readers (LAX, SFO, JFK) in USD",
                "angle": "California filming locations: Carmel-by-the-Sea public places, San Francisco Dirty Harry locations, Alcatraz, Mono Lake, Sonora (private ranch explicitly NOT visitable)",
                "suggested_slug": "/journal/clint-eastwood-movies-filming-locations-visit-2027",
                "suggested_cards": ["san-francisco", "los-angeles", "las-vegas"],
            },
            "de": {
                "geo_pref": "AT",
                "origin": "Austria & Germany (VIE, SZG, MUC) in EUR",
                "angle": "Hohenwerfen Castle (Where Eagles Dare) near Werfen, direct train from Salzburg, fortress tour & falconry cost, combine with Salzburg and Vienna",
                "suggested_slug": "/de/journal/clint-eastwood-hohenwerfen-burg-besuchen-2027",
                "suggested_cards": ["vienna", "munich"],
            },
            "es": {
                "geo_pref": "ES",
                "origin": "Spain (MAD, AGP, BCN) in EUR",
                "angle": "Tabernas Desert (Almeria), Oasys MiniHollywood, Los Albaricoques, Cabo de Gata, and Sad Hill Cemetery in Burgos (Spaghetti Western route)",
                "suggested_slug": "/es/journal/clint-eastwood-tabernas-sad-hill-ruta-2027",
                "suggested_cards": ["madrid", "barcelona"],
            },
            "fr": {
                "geo_pref": "FR",
                "origin": "France, Belgium & Geneva (CDG, ORY, BRU, GVA) in EUR / CHF",
                "angle": "Europe-only filming locations route from Paris: Spain Tabernas, Austria Hohenwerfen, and Italy Leone sites with real train and flight budgets",
                "suggested_slug": "/fr/journal/clint-eastwood-lieux-tournage-europe-paris-2027",
                "suggested_cards": ["paris", "barcelona", "vienna", "italy"],
            },
            "it": {
                "geo_pref": "IT",
                "origin": "Italy (MXP, FCO) in EUR",
                "angle": "Sergio Leone & Cinecitta in Rome first, Italian Spaghetti Western heritage, plus spring/autumn flight add-on to Almeria",
                "suggested_slug": "/it/journal/clint-eastwood-sergio-leone-luoghi-western-2027",
                "suggested_cards": ["italy", "madrid", "barcelona"],
            },
        },
    }
}


def load_country_tiers() -> dict:
    data = json.loads(TIERS_PATH.read_text(encoding="utf-8"))
    t1 = list(data.get("tier_1_core", [])) + list(data.get("tier_1_high_income_additions", []))
    t2 = list(data.get("tier_2", []))
    t3 = list(data.get("tier_3_priority_80_pct", []))
    return {"tier_1": t1, "tier_2": t2, "tier_3": t3}


def load_serpapi_key() -> str:
    key = os.environ.get("SERPAPI_API_KEY", "").strip()
    if not key and ENV_PATH.is_file():
        for line in ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if s.startswith("SERPAPI_API_KEY="):
                return s.split("=", 1)[1].strip().strip('"').strip("'")
    return key


def parse_traffic_int(val: str) -> int:
    s = (val or "").upper().replace(",", "").replace("+", "").strip()
    mult = 1
    if s.endswith("M"):
        mult = 1_000_000
        s = s[:-1]
    elif s.endswith("K"):
        mult = 1_000
        s = s[:-1]
    try:
        return int(float(s) * mult)
    except ValueError:
        return 0


def classify_trend(query: str, context: str) -> tuple[str, str]:
    combined = f"{query} {context}"
    for regex, reason in KILL_RULES:
        if regex.search(combined):
            return "AUTO_KILL", reason
    if TRAVEL_RE.search(combined):
        return "TRAVEL_KEEP", "Direct travel/tourism/destination/cost/event signal"
    return "REVIEW_ANGLE", "Verify whether a genuine location/event/travel angle exists or kill"


def normalize_entity_key(query: str) -> str:
    q = re.sub(
        r"[^a-z0-9\u00c0-\u024f\u0400-\u04ff\u0600-\u06ff\u3040-\u30ff\u4e00-\u9fff]+",
        " ",
        query.lower(),
    ).strip()
    if "clint eastwood" in q:
        return "clint-eastwood"
    if "al ahli" in q and "al nassr" in q:
        return "al-ahli-vs-al-nassr"
    if "supermoon" in q or "supermond" in q or "full moon" in q:
        return "cold-supermoon"
    if "christmas 2026" in q or q in {"weihnachten", "navidad"}:
        return "christmas-2026"
    if "el gordo" in q or "loteria navidad" in q or "aranda de duero" in q:
        return "el-gordo-2026"
    if "world cup" in q:
        return "world-cup"
    if "olympics" in q:
        return "olympics"
    tokens = [t for t in q.split() if len(t) > 2 and t not in {"the", "and", "for", "with", "vs", "sau", "saudi"}]
    return "-".join(tokens[:3]) or q


def compute_rank_score(traffic_num: int, hours: int, growth_pct: int, tier_num: int, active: bool) -> float:
    base_vol = max(traffic_num, 100)
    recency = WINDOW_RECENCY_BONUS.get(hours, 1.0)
    if hours == 168 and base_vol >= 500_000:
        recency = 2.2
    growth_mult = 1.0 + min(growth_pct, 2000) / 1000.0
    active_mult = 1.25 if active else 0.75
    tier_mult = {1: 1.35, 2: 1.10, 3: 1.0}.get(tier_num, 1.0)
    return round(base_vol * recency * growth_mult * active_mult * tier_mult, 1)


def detect_and_expand_global_trends(all_travel_items: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    """
    Groups items across all windows and geos by normalized entity key.
    Triggers Global Trend Expansion when:
      - Active in >= 3 Tier 1 countries, OR
      - Combined volume across geos > 500,000, OR
      - Rank #1 in any Tier 1 country at >= 100,000.

    Returns:
      (global_expansion_slots, local_single_items, rollover_global_slots)
    """
    grouped: dict[str, list[dict]] = {}
    for item in all_travel_items:
        ekey = normalize_entity_key(item["query"])
        grouped.setdefault(ekey, []).append(item)

    global_entities = []
    local_single_items = []

    for ekey, entries in grouped.items():
        # Sort entries by rank_score descending
        entries.sort(key=lambda x: -x["rank_score"])
        active_t1_geos = {e["geo"] for e in entries if e["tier"] == 1 and str(e.get("status", "Active")).lower() == "active"}
        # Deduplicate volume per (geo, window) before summing combined cross-geo volume
        seen_gw = set()
        total_vol = 0
        for e in entries:
            gw = (e["geo"], e["window"])
            if gw not in seen_gw:
                seen_gw.add(gw)
                total_vol += e.get("volume_num", 0)
        is_top1_t1_100k = any(
            e["tier"] == 1 and e.get("geo_rank", 99) == 1 and e.get("volume_num", 0) >= 100_000
            for e in entries
        )

        is_global = (
            len(active_t1_geos) >= 3
            or total_vol > 500_000
            or is_top1_t1_100k
        )

        if not is_global:
            # Non-global trend: keep the single highest-ranked country/window entry
            local_single_items.append(entries[0])
            continue

        # Build ONE combined Trend Proof block merging all windows and geos
        proof_parts = []
        seen_proof = set()
        for e in entries:
            p_key = (e["geo"], e["window"], e["query"].lower())
            if p_key in seen_proof:
                continue
            seen_proof.add(p_key)
            proof_parts.append(
                f"{e['geo']} {e['window']} {e['volume']} ({e['query']}, {e['news_source']})"
            )
        combined_proof = " | ".join(proof_parts[:6])
        if len(proof_parts) > 6:
            combined_proof += f" | +{len(proof_parts) - 6} more geos/windows"

        is_sensitive = bool(
            SENSITIVE_DEATH_DISASTER_RE.search(
                " ".join(f"{e['query']} {e.get('news_title', '')}" for e in entries[:5])
            )
        )
        blueprint = GLOBAL_ANGLE_BLUEPRINTS.get(ekey)

        # Pick distinct language/origin localized expansion slots (max 5 per drop, rest rolled over)
        chosen_langs = set()
        expanded_slots = []
        rollover_slots = []

        # If a curated multi-angle blueprint exists (e.g., Clint Eastwood), ensure distinct language angles
        # in priority order matching active geos first
        lang_order = ["en", "de", "es", "fr", "it", "pt", "nl", "ja", "ko", "ar"]
        by_lang: dict[str, dict] = {}
        for e in entries:
            prof = GEO_LOCALIZATION_PROFILE.get(e["geo"], {"lang": "en", "currency": "USD", "airports": "Major Hub", "origin": f"{e['geo']} readers"})
            lang_code = prof["lang"]
            # Prefer AT over DE for German if both present and AT has strong angle, otherwise highest rank
            if lang_code not in by_lang:
                by_lang[lang_code] = e
            elif blueprint and blueprint["angles_by_lang"].get(lang_code, {}).get("geo_pref") == e["geo"]:
                by_lang[lang_code] = e

        ordered_langs = [l for l in lang_order if l in by_lang] + [l for l in by_lang if l not in lang_order]
        combined_score = max(e["rank_score"] for e in entries) + total_vol * 0.25

        for lang_code in ordered_langs:
            rep = by_lang[lang_code]
            if lang_code in chosen_langs:
                continue
            chosen_langs.add(lang_code)
            prof = GEO_LOCALIZATION_PROFILE.get(
                rep["geo"],
                {"lang": lang_code, "currency": "USD", "airports": "Major Hub", "origin": f"{rep['geo']} readers"},
            )
            bp_angle = blueprint["angles_by_lang"].get(lang_code) if blueprint else None
            slot = dict(rep)
            slot["entity_key"] = ekey
            slot["is_global_trend"] = True
            slot["global_trigger"] = (
                f"Active T1 geos={len(active_t1_geos)}, combined_vol={total_vol:,}+, top1_T1_100k={is_top1_t1_100k}"
            )
            slot["target_lang"] = lang_code
            slot["origin_profile"] = bp_angle["origin"] if bp_angle else f"{prof['origin']} ({prof['airports']}) in {prof['currency']}"
            slot["distinct_travel_angle"] = (
                bp_angle["angle"]
                if bp_angle
                else f"Localized {lang_code.upper()} travel angle from {prof['airports']} in {prof['currency']} for '{rep['query']}'"
            )
            slot["suggested_pillar"] = blueprint["pillar"] if blueprint else "trending-now"
            slot["primary_tag"] = blueprint["primary_tag"] if blueprint else "Trending Now"
            slot["suggested_slug"] = bp_angle["suggested_slug"] if bp_angle else ""
            slot["suggested_cards"] = bp_angle["suggested_cards"] if bp_angle else []
            slot["sensitive_global_gate"] = bool(is_sensitive or (blueprint and blueprint.get("sensitive")))
            slot["review_after_hours"] = 72 if slot["sensitive_global_gate"] else 168
            slot["combined_trend_proof"] = combined_proof
            slot["trend_proof"] = combined_proof
            slot["global_rank_score"] = round(combined_score, 1)
            slot["expansion_order"] = len(expanded_slots) + 1

            if len(expanded_slots) < GLOBAL_TREND_MAX_PER_DROP:
                expanded_slots.append(slot)
            else:
                rollover_slots.append(slot)

        # Also add remaining unchosen geos from the same global trend to rollover info
        for e in entries:
            if not any(s["geo"] == e["geo"] and s["window"] == e["window"] for s in expanded_slots):
                rollover_slots.append(
                    {
                        "entity_key": ekey,
                        "geo": e["geo"],
                        "tier": e["tier"],
                        "window": e["window"],
                        "query": e["query"],
                        "volume": e["volume"],
                        "status": e.get("status", "Active"),
                        "rollover_reason": "Cap max 5 localized posts per global trend per drop; roll remaining geos/languages to next run if still Active",
                    }
                )

        global_entities.append(
            {
                "entity_key": ekey,
                "combined_score": combined_score,
                "combined_trend_proof": combined_proof,
                "expanded_slots": expanded_slots,
                "rollover_slots": rollover_slots,
            }
        )

    global_entities.sort(key=lambda g: -g["combined_score"])
    global_slots_ordered = []
    rollover_all = []
    for g in global_entities:
        global_slots_ordered.extend(g["expanded_slots"])
        rollover_all.extend(g["rollover_slots"])

    return global_slots_ordered, local_single_items, rollover_all


def fetch_rss_geo(geo: str, tier_num: int, top_per_geo: int, delay_s: float = 0.25, no_cache: bool = False) -> dict:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f"rss_{geo}.json"
    if not no_cache and cache_file.is_file():
        age = time.time() - cache_file.stat().st_mtime
        if age < CACHE_TTL_SECONDS:
            try:
                cached = json.loads(cache_file.read_text(encoding="utf-8"))
                cached["items"] = cached.get("items", [])[:top_per_geo]
                return cached
            except Exception:
                pass

    url = f"https://trends.google.com/trending/rss?geo={urllib.parse.quote(geo)}"
    xml_bytes = None
    last_err = None
    for attempt in range(3):
        if delay_s > 0:
            time.sleep(delay_s * (attempt + 1))
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0.0.0 Safari/537.36",
                "Accept": "application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                xml_bytes = resp.read()
            break
        except urllib.error.HTTPError as exc:
            last_err = str(exc)
            if exc.code == 429:
                time.sleep(2.5 * (attempt + 1))
                continue
            break
        except Exception as exc:
            last_err = str(exc)
            break

    if xml_bytes is None:
        return {"geo": geo, "tier": tier_num, "source": "rss-24h", "error": last_err or "fetch failed", "items": []}

    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        return {"geo": geo, "tier": tier_num, "source": "rss-24h", "error": f"XML parse error: {exc}", "items": []}

    ns = {"ht": "https://trends.google.com/trending/rss"}
    items = []
    for raw_rank, item in enumerate(root.findall("./channel/item"), start=1):
        query = (item.findtext("title") or "").strip()
        traffic = (item.findtext("ht:approx_traffic", default="", namespaces=ns) or "").strip() or "Active"
        traffic_num = parse_traffic_int(traffic)
        pub_date = (item.findtext("pubDate") or "").strip()
        news_el = item.find("ht:news_item", namespaces=ns)
        news_title = ""
        news_source = "Google Trends"
        if news_el is not None:
            news_title = (news_el.findtext("ht:news_item_title", default="", namespaces=ns) or "").strip()
            news_source = (news_el.findtext("ht:news_item_source", default="", namespaces=ns) or "").strip() or "Google Trends"

        verdict, reason = classify_trend(query, news_title)
        score = compute_rank_score(traffic_num, hours=24, growth_pct=500, tier_num=tier_num, active=True)
        items.append(
            {
                "geo": geo,
                "tier": tier_num,
                "geo_rank": raw_rank,
                "window": "24h",
                "hours": 24,
                "query": query,
                "volume": traffic,
                "volume_num": traffic_num,
                "growth": "Active",
                "status": "Active",
                "news_source": news_source,
                "news_title": news_title,
                "high_interest_region": "",
                "pub_date": pub_date,
                "verdict": verdict,
                "verdict_reason": reason,
                "rank_score": score,
                "ui_url": f"https://trends.google.com/trending?geo={geo}&hours=24",
                "trend_proof": f"{geo} | 24h | {query} | {traffic} | Active | {news_source}",
            }
        )

    order_map = {"TRAVEL_KEEP": 0, "REVIEW_ANGLE": 1, "AUTO_KILL": 2}
    items.sort(key=lambda x: (order_map.get(x["verdict"], 9), -x["rank_score"]))
    result = {"geo": geo, "tier": tier_num, "source": "rss-24h", "error": None, "items": items}
    try:
        cache_file.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass
    return {"geo": geo, "tier": tier_num, "source": "rss-24h", "error": None, "items": items[:top_per_geo]}


def fetch_serpapi_geo(geo: str, tier_num: int, windows: list[int], top_per_geo: int, api_key: str) -> dict:
    all_items = []
    for hours in windows:
        params = urllib.parse.urlencode(
            {
                "engine": "google_trends_trending_now",
                "geo": geo,
                "hours": str(hours),
                "api_key": api_key,
            }
        )
        url = f"https://serpapi.com/search.json?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": "GoploraaTrendsBot/2.1"})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception:
            continue

        win_label = "7d" if hours == 168 else f"{hours}h"
        for raw_rank, row in enumerate(data.get("trending_searches", []), start=1):
            query = str(row.get("query") or "").strip()
            if not query:
                continue
            vol_num = row.get("search_volume") if isinstance(row.get("search_volume"), int) else 0
            vol_str = f"{vol_num:,}+" if vol_num else "Active"
            inc = row.get("increase_percentage") if isinstance(row.get("increase_percentage"), int) else 0
            inc_str = f"+{inc}%" if inc else "Active"
            active = bool(row.get("active", True))
            status_str = "Active" if active else "Ended"
            cats = ", ".join(c.get("name", "") for c in row.get("categories", []) if isinstance(c, dict))
            verdict, reason = classify_trend(query, cats)
            score = compute_rank_score(vol_num, hours=hours, growth_pct=inc, tier_num=tier_num, active=active)
            all_items.append(
                {
                    "geo": geo,
                    "tier": tier_num,
                    "geo_rank": raw_rank,
                    "window": win_label,
                    "hours": hours,
                    "query": query,
                    "volume": vol_str,
                    "volume_num": vol_num,
                    "growth": inc_str,
                    "status": status_str,
                    "news_source": cats or "Google Trends",
                    "news_title": cats,
                    "high_interest_region": "",
                    "pub_date": str(row.get("start_timestamp") or ""),
                    "verdict": verdict,
                    "verdict_reason": reason,
                    "rank_score": score,
                    "ui_url": f"https://trends.google.com/trending?geo={geo}&hours={hours}",
                    "trend_proof": f"{geo} | {win_label} | {query} | {vol_str} ({inc_str}) | {status_str} | {cats or 'Google Trends'}",
                }
            )

    if not all_items:
        return fetch_rss_geo(geo, tier_num, top_per_geo)

    order_map = {"TRAVEL_KEEP": 0, "REVIEW_ANGLE": 1, "AUTO_KILL": 2}
    all_items.sort(key=lambda x: (order_map.get(x["verdict"], 9), -x["rank_score"]))
    return {"geo": geo, "tier": tier_num, "source": f"serpapi-{','.join(str(w) for w in windows)}", "error": None, "items": all_items[:top_per_geo]}


def assign_post_selection_clusters(selected_20: list[dict]) -> list[dict]:
    cluster_names = ["Cluster A (#1-5)", "Cluster B (#6-10)", "Cluster C (#11-15)", "Cluster D (#16-20)"]
    ranked = []
    for idx, item in enumerate(selected_20):
        c_idx = min(idx // 5, 3)
        enriched = dict(item)
        enriched["global_rank"] = idx + 1
        enriched["approval_cluster"] = cluster_names[c_idx]
        ranked.append(enriched)
    return ranked


def select_20_with_global_expansion(all_travel_items: list[dict]) -> tuple[list[dict], list[dict]]:
    """
    Applies Global Trend Expansion (max 5 localized posts per global trend per drop)
    and fills exact 12 Tier 1 + 5 Tier 2 + 3 Tier 3 = 20 drop quota.
    Global trends count as 1 trend for ranking while each localized post counts
    toward the 20-post and Tier quotas (taking Ranks #1-5 = Cluster A when top).
    """
    global_slots, local_items, global_rollover = detect_and_expand_global_trends(all_travel_items)

    # Combine global slots (already ordered by global trend combined score) + local items per Tier
    tier_buckets = {1: [], 2: [], 3: []}
    for slot in global_slots:
        tier_buckets[slot["tier"]].append(slot)
    for item in sorted(local_items, key=lambda x: -x["rank_score"]):
        item_copy = dict(item)
        item_copy["is_global_trend"] = False
        tier_buckets[item_copy["tier"]].append(item_copy)

    selected = tier_buckets[1][:12] + tier_buckets[2][:5] + tier_buckets[3][:3]
    # Keep top Global Trend expanded family contiguous at top ranks (#1-5 = Cluster A),
    # then sort remaining items by rank_score
    selected.sort(
        key=lambda x: (
            0 if x.get("is_global_trend") else 1,
            -x.get("global_rank_score", x["rank_score"]),
            x.get("expansion_order", 99),
            -x["rank_score"],
        )
    )
    return assign_post_selection_clusters(selected[:20]), global_rollover


def run_clint_eastwood_reference_test() -> int:
    """
    Reference test case: Clint Eastwood global trend across 8 country/window signals
    plus secondary local trends. Verifies ONE Global Trend detection, merged Trend Proof,
    5 distinct localized angles (en/US, de/AT, es/ES, fr/FR, it/IT) taking Cluster A #1-5,
    and remaining geos (DE, GB, etc.) rolled to next run.
    """
    sample_items = [
        {"geo": "US", "tier": 1, "geo_rank": 1, "window": "7d", "hours": 168, "query": "clint eastwood", "volume": "5M+", "volume_num": 5_000_000, "growth": "+1,000%", "status": "Active", "news_source": "The New York Times", "news_title": "Clint Eastwood dies at 96", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(5_000_000, 168, 1000, 1, True)},
        {"geo": "US", "tier": 1, "geo_rank": 2, "window": "24h", "hours": 24, "query": "clint eastwood movies", "volume": "1M+", "volume_num": 1_000_000, "growth": "+1,000%", "status": "Active", "news_source": "The New York Times", "news_title": "Classic Clint Eastwood movies", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(1_000_000, 24, 1000, 1, True)},
        {"geo": "AT", "tier": 1, "geo_rank": 4, "window": "48h", "hours": 48, "query": "clint eastwood", "volume": "20K+", "volume_num": 20_000, "growth": "+1,000%", "status": "Active", "news_source": "The New York Times", "news_title": "Clint Eastwood in Austria / Hohenwerfen", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(20_000, 48, 1000, 1, True)},
        {"geo": "DE", "tier": 1, "geo_rank": 3, "window": "24h", "hours": 24, "query": "clint eastwood", "volume": "100K+", "volume_num": 100_000, "growth": "+1,000%", "status": "Active", "news_source": "DER SPIEGEL", "news_title": "Clint Eastwood Filme", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(100_000, 24, 1000, 1, True)},
        {"geo": "ES", "tier": 1, "geo_rank": 2, "window": "24h", "hours": 24, "query": "clint eastwood", "volume": "100K+", "volume_num": 100_000, "growth": "+1,000%", "status": "Active", "news_source": "EL PAIS", "news_title": "Clint Eastwood en Almeria y Tabernas", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(100_000, 24, 1000, 1, True)},
        {"geo": "FR", "tier": 1, "geo_rank": 2, "window": "24h", "hours": 24, "query": "clint eastwood", "volume": "100K+", "volume_num": 100_000, "growth": "+1,000%", "status": "Active", "news_source": "Le Monde", "news_title": "Clint Eastwood cinema", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(100_000, 24, 1000, 1, True)},
        {"geo": "IT", "tier": 1, "geo_rank": 2, "window": "24h", "hours": 24, "query": "clint eastwood", "volume": "100K+", "volume_num": 100_000, "growth": "+1,000%", "status": "Active", "news_source": "Corriere", "news_title": "Clint Eastwood e Sergio Leone", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(100_000, 24, 1000, 1, True)},
        {"geo": "GB", "tier": 1, "geo_rank": 1, "window": "24h", "hours": 24, "query": "clint eastwood", "volume": "200K+", "volume_num": 200_000, "growth": "+1,000%", "status": "Active", "news_source": "BBC", "news_title": "Clint Eastwood dies at 96", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(200_000, 24, 1000, 1, True)},
        {"geo": "NL", "tier": 1, "geo_rank": 4, "window": "24h", "hours": 24, "query": "clint eastwood", "volume": "50K+", "volume_num": 50_000, "growth": "+900%", "status": "Active", "news_source": "NOS", "news_title": "Clint Eastwood", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(50_000, 24, 900, 1, True)},
        {"geo": "PT", "tier": 1, "geo_rank": 4, "window": "24h", "hours": 24, "query": "clint eastwood", "volume": "20K+", "volume_num": 20_000, "growth": "+800%", "status": "Active", "news_source": "Publico", "news_title": "Clint Eastwood", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(20_000, 24, 800, 1, True)},
        # Secondary non-Eastwood Tier 1 trends to prove Cluster B starts cleanly at Rank #6
        {"geo": "US", "tier": 1, "geo_rank": 5, "window": "4h", "hours": 4, "query": "beach", "volume": "2K+", "volume_num": 2_000, "growth": "+1,000%", "status": "Active", "news_source": "Los Angeles Times", "news_title": "California beaches", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(2_000, 4, 1000, 1, True), "trend_proof": "US | 4h | beach | 2K+ | Active | Los Angeles Times"},
        {"geo": "US", "tier": 1, "geo_rank": 6, "window": "24h", "hours": 24, "query": "yen", "volume": "10K+", "volume_num": 10_000, "growth": "+1,000%", "status": "Active", "news_source": "Bloomberg.com", "news_title": "Yen exchange rate", "verdict": "TRAVEL_KEEP", "rank_score": compute_rank_score(10_000, 24, 1000, 1, True), "trend_proof": "US | 24h | yen | 10K+ | Active | Bloomberg.com"},
    ]

    selected, rollover = select_20_with_global_expansion(sample_items)
    eastwood_selected = [s for s in selected if s.get("entity_key") == "clint-eastwood"]
    langs = [s["target_lang"] for s in eastwood_selected]

    print("=== GLOBAL TREND EXPANSION REFERENCE TEST (CLINT EASTWOOD 10 SIGNALS -> 1 GLOBAL TREND -> 5 ANGLES) ===")
    assert len(eastwood_selected) == 5, f"Expected 5 localized slots, got {len(eastwood_selected)}"
    assert langs == ["en", "de", "es", "fr", "it"], f"Expected ['en','de','es','fr','it'], got {langs}"
    assert all(s["approval_cluster"] == "Cluster A (#1-5)" for s in eastwood_selected), "Expected Cluster A (#1-5)"
    assert all(s["sensitive_global_gate"] and s["review_after_hours"] == 72 for s in eastwood_selected), "Expected 72h sensitive gate"

    print(f"TRIGGER: {eastwood_selected[0]['global_trigger']}")
    print(f"COMBINED TREND PROOF:\n  {eastwood_selected[0]['combined_trend_proof']}\n")
    print("EXPANDED LOCALIZED SLOTS (MAX 5 PER DROP, CLUSTER A #1-5):")
    for s in eastwood_selected:
        print(
            f"  #{s['global_rank']:02d} [{s['approval_cluster']}] [{s['target_lang'].upper()} / {s['geo']}] "
            f"pillar={s['suggested_pillar']} | tag={s['primary_tag']} | reviewAfter=72h | sensitive={s['sensitive_global_gate']}"
        )
        print(f"      Origin: {s['origin_profile']}")
        print(f"      Angle:  {s['distinct_travel_angle']}")
        print(f"      Slug:   {s['suggested_slug']}")

    print("\nNEXT RANKED NON-GLOBAL TRENDS (CLUSTER B #6+):")
    for s in selected[5:]:
        print(f"  #{s['global_rank']:02d} [{s['approval_cluster']}] [{s['geo']}] {s['trend_proof']}")

    print(f"\nROLLOVER POOL FOR NEXT RUN ({len(rollover)} remaining geo/window entries held cleanly for tomorrow if still Active):")
    for r in rollover[:5]:
        print(f"  - [{r.get('geo')}] {r.get('query')} ({r.get('window')}, {r.get('volume')})")

    print("\nREFERENCE TEST RESULT: PASSED (1 Global Trend detected, 5 distinct localized angles proposed, 0 duplicates)")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Trend-First + Global Trend Expansion scanner (Tier 1 -> Tier 2 -> Tier 3)."
    )
    parser.add_argument("--test-global-expansion", action="store_true", help="Run Clint Eastwood 5-angle Global Trend Expansion reference test")
    parser.add_argument("--geos", default="", help="Comma-separated ISO-2 country codes (e.g., US,AT,DE,GB)")
    parser.add_argument("--tier", type=int, choices=[1, 2, 3], default=None, help="Scan ALL countries in Tier 1 (29), Tier 2 (51), or Tier 3 (72)")
    parser.add_argument("--all-tiers", action="store_true", help="Scan ALL 152 countries in strict Tier 1 -> Tier 2 -> Tier 3 order")
    parser.add_argument("--windows", default="4,24,48,168", help="Timeframes in hours when SERPAPI_API_KEY is set (default: 4,24,48,168)")
    parser.add_argument("--top-per-geo", type=int, default=20, help="Max ranked candidates retained per country (default: 20)")
    parser.add_argument("--travel-only", action="store_true", help="Display only TRAVEL_KEEP candidates")
    parser.add_argument("--workers", type=int, default=4, help="Polite concurrency limit (default: 4 to avoid HTTP 429)")
    parser.add_argument("--delay", type=float, default=0.25, help="Polite per-request delay in seconds (default: 0.25)")
    parser.add_argument("--no-cache", action="store_true", help="Bypass 15-minute local disk cache")
    parser.add_argument("--pool-out", default="", help="Save full ranked Tier 1/2/3 candidate pool + Top-20 selection JSON")
    args = parser.parse_args()

    if args.test_global_expansion:
        sys.exit(run_clint_eastwood_reference_test())

    tiers = load_country_tiers()
    tier_lookup = {}
    for g in tiers["tier_1"]:
        tier_lookup[g] = 1
    for g in tiers["tier_2"]:
        tier_lookup[g] = 2
    for g in tiers["tier_3"]:
        tier_lookup[g] = 3

    if args.geos:
        geos = [g.strip().upper() for g in args.geos.split(",") if g.strip()]
    elif args.tier == 1:
        geos = tiers["tier_1"]
    elif args.tier == 2:
        geos = tiers["tier_2"]
    elif args.tier == 3:
        geos = tiers["tier_3"]
    elif args.all_tiers:
        geos = tiers["tier_1"] + tiers["tier_2"] + tiers["tier_3"]
    else:
        geos = tiers["tier_1"]

    windows = [int(w.strip()) for w in args.windows.split(",") if w.strip().isdigit()]
    serpapi_key = load_serpapi_key()
    use_serpapi = bool(serpapi_key)

    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futs = {}
        for geo in geos:
            t_num = tier_lookup.get(geo, 3)
            if use_serpapi:
                futs[pool.submit(fetch_serpapi_geo, geo, t_num, windows, args.top_per_geo, serpapi_key)] = geo
            else:
                futs[pool.submit(fetch_rss_geo, geo, t_num, args.top_per_geo, args.delay, args.no_cache)] = geo
        for fut in as_completed(futs):
            results.append(fut.result())

    geo_order = {g: idx for idx, g in enumerate(geos)}
    results.sort(key=lambda r: geo_order.get(r["geo"], 999))

    mode_label = f"SerpApi ({args.windows}h)" if use_serpapi else "Official Google Trends Live RSS (24h active board)"
    print(f"=== TREND-FIRST + GLOBAL EXPANSION SCAN ({len(geos)} geos | {mode_label}) ===")

    all_travel_items = []
    killed_count = 0
    ok_geos = 0
    for res in results:
        if res["error"]:
            continue
        ok_geos += 1
        for it in res["items"]:
            if it["verdict"] == "TRAVEL_KEEP":
                all_travel_items.append(it)
            elif it["verdict"] == "AUTO_KILL":
                killed_count += 1

    clustered_top20, global_rollover = select_20_with_global_expansion(all_travel_items)

    print(
        f"Active geos returned: {ok_geos}/{len(geos)} | "
        f"Total Travel-Keep signals: {len(all_travel_items)} | "
        f"Auto-Killed non-travel noise: {killed_count}\n"
    )

    if clustered_top20:
        print("=== TOP 20 SELECTION (GLOBAL EXPANSION MAX 5 + LOCAL TRENDS, CLUSTERS A-D) ===")
        for row in clustered_top20:
            g_tag = f"GLOBAL:{row['target_lang'].upper()}" if row.get("is_global_trend") else f"LOCAL:{row['geo']}"
            print(
                f"  #{row['global_rank']:02d} [{row['approval_cluster']}] [T{row['tier']}] [{g_tag}] "
                f"{row['trend_proof']}"
            )
            if row.get("is_global_trend"):
                print(f"       Angle: {row['distinct_travel_angle']}")
            elif row.get("news_title"):
                print(f"       Headline: {row['news_title'][:110]}")

    if args.pool_out:
        out_payload = {
            "mode": mode_label,
            "geos_scanned": len(geos),
            "geos_with_active_feed": ok_geos,
            "global_trend_max_per_drop": GLOBAL_TREND_MAX_PER_DROP,
            "global_trend_max_per_day": GLOBAL_TREND_MAX_PER_DAY,
            "quota_selection_top20": clustered_top20,
            "global_rollover_pool": global_rollover,
            "per_geo_results": results,
        }
        out_p = Path(args.pool_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(out_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nSaved full Global Expansion + Trend-First pool JSON to {out_p}")


if __name__ == "__main__":
    main()
