#!/usr/bin/env python3
"""
100-Point Editorial Scoring & Filtering Engine (Features 1, 2, 3, 5, 6, 7)
for Goploraa Journal Desk.

Turns raw Google Trends scans into an editorial filter that decides what Goploraa
can genuinely rank for, monetize, and keep evergreen.

Scoring Breakdown (Total = 100 max, Publish Threshold >= 65):
  1. Trend Volume (0-20 pts)
  2. Travel Intent Score (0-30 pts; < 15 = AUTO-KILL)
  3. SERP Winnability Check (0-20 pts; Weather/Live Score/Bank/News-owned = AUTO-KILL)
  4. Lifespan & Expiry Class (0-20 pts: Evergreen 16-20, Timely 10-14, Ephemeral 0-5; max 20% ephemeral)
  5. Destination Fit & Monetization (0-10 pts; must fit live Goploraa cards + affiliate intent)
  6. YMYL Risk Filter (0 or -10 penalty; forced YMYL travel angle = AUTO-KILL)
  7. Flexible Quota Ceiling (quota is a ceiling, never a forced target)

Usage:
  python score_editorial_candidates.py --pool F:\\BestPlaces\\Goplora\\Research\\trend_pool_2026-12-25_morning.json --ceiling 50 --out F:\\BestPlaces\\Goplora\\Research\\editorial_scored_latest.json
"""

import argparse
import json
from pathlib import Path
import re
import sys

PUBLISH_THRESHOLD = 65
MIN_TRAVEL_INTENT = 15
MAX_EPHEMERAL_SHARE = 0.20

# Feature 1: Generic single-word / non-travel-intent phrases -> AUTO-KILL
GENERIC_NO_INTENT_EXACT = {
    "vreme",
    "clima",
    "tiempo de mañana",
    "tiempo mañana",
    "weather",
    "weather tomorrow",
    "weather today",
    "weather forecast",
    "météo demain",
    "clima para amanhã",
    "hava durumu",
    "내일 날씨",
    "supermercado abierto hoy",
    "hvilke butikker har åbent d 25 december",
    "aéroport",
    "hbo",
    "hbo max",
    "cuba",
    "canada banks",
    "merry christmas",
    "feliz navidad",
    "feliz natal",
    "christmas",
    "25 december",
    "25 de diciembre",
    "24 de diciembre",
    "december 24",
    "play store",
    "whatsapp",
    "nike",
    "roblox",
    "iphone 15",
    "chatgpt",
    "netflix",
    "넷플릭스",
    "streaming",
    "trivia",
    "homelessness",
    "ciberataque",
    "cyberangreb",
    "phishing",
    "banking cyber attack",
    "fraud",
    "theft",
    "pfand",
    "imposta",
    "benzín",
    "бензин",
    "газ",
    "peniaze",
    "thuế",
    "starbucks",
    "taxi",
    "iraq",
    "rússia",
    "украйна",
    "ethiopia",
    "colombia",
    "ghana",
    "românia",
    "turkmenistan",
    "bélgica",
    "trinité-et-tobago",
    "sabah",
    "johor",
    "sk83",
    "lottery",
    "xổ số miền nam ngày 25 tháng 12",
    "trực tiếp xổ số miền nam",
    "bt",
    "yle",
    "bbc",
    "cnn",
    "sbs",
    "expressen",
    "france 2",
    "digi sport",
    "tipsbladet",
    "prensa libre",
    "correio braziliense",
    "svenska dagbladet",
    "finansavisen",
    "äripäev",
    "2027",
}

# Patterns that signal SERP is owned by live scores, weather widgets, or non-travel news
LIVE_SCORE_OR_ROUTINE_SPORT_RE = re.compile(
    r"\b(vs|ضد|–|-)\b.*\b(al ahly|ceramica|trabzonspor|sebat|beşiktaş|eskişehirspor|katropa|road warriors|sydney kings|illawarra|india vs sri lanka|thailand vs uzbekistan|packers|bears|bills|broncos|lakers|man utd|spurs|arsenal|real madrid|fcsb|hapoel|הפועל|نادي الوداد)\b|"
    r"\b(ball by ball|live score|standings|confirmed lineups|box score|transfer|leaves spurs|wicket|t20i|psl deal|free agent|betting tips)\b",
    re.I,
)

FORCED_YMYL_KILL_RE = re.compile(
    r"\b(canada banks|run low on cash|banking cyber attack|ciberataque|cyberattack|drone restrictions|defence sites|aerial operations over united kingdom|military strikes|possible strikes on cuba|tankers hit|oil blockade|missile|unmanned object shot down|terror|إحباط مخطط|حوثيون|murdered|stabbed to death|found dead|boating tragedy|died on christmas)\b",
    re.I,
)

# High-value travel decision signals (Feature 1)
STRONG_TRAVEL_DECISION_PATTERNS = [
    (r"\b(harry potter|hbo harry potter|hagrid|nick frost|bel powley|paapa essiedu)\b", 26, "evergreen", "UK & Scotland filming locations, studio tour & 2027 route planning", ["london", "edinburgh", "scotland"], 18, 9),
    (r"\b(digital identity malaysia|mdac|digital arrival card|foreign visitors)\b", 29, "evergreen", "Malaysia MDAC mandatory digital arrival card & KL/Langkawi entry guide", ["malaysia", "singapore", "thailand"], 19, 10),
    (r"\b(malaysian ringgit|currencies fared|exchange rate|yen)\b", 25, "timely", "Currency-shift holiday budget & purchasing-power comparison", ["malaysia", "japan", "thailand", "singapore"], 16, 9),
    (r"\b(česko|driving rules|vignette|edalnice|pravidlá pre vodičov)\b", 28, "evergreen", "Czechia Jan 2027 24h e-vignette & Central Europe road-trip guide", ["prague", "budapest", "poland", "vienna"], 19, 9),
    (r"\b(camino de los yungas|strada della morte)\b", 27, "evergreen", "Bolivia Yungas Road / La Paz & Salar de Uyuni adventure safety & budget", ["bolivia", "peru", "chile"], 18, 9),
    (r"\b(åremorden|netflix.*deckarsuccé)\b", 25, "evergreen", "Swedish Lapland / Åre winter ski & filming-location travel budget", ["sweden", "norway", "lapland"], 18, 9),
    (r"\b(مطار أبها|منطقة عسير|abha.*airport)\b", 26, "evergreen", "Asir & Abha mountain tourism gateway in Saudi Arabia + Gulf escape costs", ["saudi-arabia", "oman", "qatar"], 17, 9),
    (r"\b(口岸|深圳灣|西九高鐵|border.*crossing)\b", 24, "timely", "Hong Kong land/HSR border congestion survival & HKG short-haul alternatives", ["taiwan", "tokyo", "thailand", "china"], 15, 9),
    (r"\b(white christmas australia|rare christmas snowfall)\b", 22, "evergreen", "Australian Alps / Tasmania & Sydney-Melbourne seasonal climate & summer travel", ["sydney", "melbourne", "new-zealand"], 16, 8),
    (r"\b(air new zealand|vancouver airport|auckland-bound)\b", 23, "timely", "Trans-Pacific Vancouver-Auckland flight disruption rights & NZ summer trip guide", ["new-zealand", "vancouver", "sydney"], 15, 9),
    (r"\b(banyana banyana|rabat|world cup play-off venue)\b", 24, "timely", "FIFA Women's World Cup Play-off in Rabat: Morocco fan travel & budget guide", ["morocco", "cape-town", "portugal"], 17, 9),
    (r"\b(schneefall|warnstufe rot|skigebiet|alpen)\b", 22, "timely", "Austria Alps snow & red alert travel safety + warm January sun alternatives", ["vienna", "swiss-alps", "canary-islands", "portugal"], 14, 8),
    (r"\b(emily in paris|אמילי בפריז)\b", 24, "evergreen", "Paris & Rome filming locations & 2027 European city-break budget", ["paris", "rome", "italy"], 17, 9),
    (r"\b(cape town attracts|investment.*cape town|hill-lewis)\b", 22, "evergreen", "Cape Town summer 2027 travel boom, safety zones & safari add-on budgets", ["cape-town", "namibia", "botswana"], 16, 9),
    (r"\b(etihad airways|gulf.*airline map)\b", 20, "timely", "Gulf hub routing shifts, flight durations & direct winter escape math", ["dubai", "oman", "qatar", "maldives"], 14, 8),
    (r"\b(mers|коронавирус|вирус|санитарный контроль на границах)\b", 21, "timely", "Central Asia border health checks (Uzbekistan/Kazakhstan) & official travel prep", ["uzbekistan", "kazakhstan", "georgia", "azerbaijan"], 15, 8),
    (r"\b(clima mexicali|temperaturas bajo cero en navidad)\b", 20, "timely", "Northern Mexico winter cold snap vs warm Puerto Vallarta & Cancun beach math", ["puerto-vallarta", "cancun", "costa-rica"], 14, 8),
    (r"\b(пет дълги уикенда.*2027|long weekends 2027)\b", 27, "evergreen", "2027 European public-holiday long weekends: best short-haul trips & budgets", ["greece", "italy", "budapest", "prague"], 18, 9),
    (r"\b(barçaland|barcelona.*2026)\b", 21, "timely", "Barcelona winter family & football travel guide vs Madrid 2027 costs", ["barcelona", "madrid", "mallorca"], 15, 9),
    (r"\b(cedric doumbe|jake paul.*dubai|dubai card|coca-cola arena)\b", 19, "timely", "Dubai winter mega-event & arena travel costs vs Doha and Muscat", ["dubai", "qatar", "oman"], 14, 8),
    (r"\b(ecrl|passenger train.*malaysia|lebuh raya)\b", 22, "evergreen", "Malaysia rail & highway holiday travel guide (KL, East Coast & Langkawi)", ["malaysia", "singapore", "thailand"], 16, 8),
    (r"\b(monsoon|chilly christmas.*hk)\b", 20, "timely", "Hong Kong winter cold snap & warm 3-hour Asian beach escapes in HKD", ["thailand", "philippines", "da-nang", "taiwan"], 15, 8),
    (r"\b(crans-montana|crans montana)\b", 19, "evergreen", "Swiss Alps ski resort safety & winter CHF trip cost breakdown", ["swiss-alps", "switzerland", "vienna"], 15, 8),
    (r"\b(las vegas.*freezing|christmas eve chill.*las vegas)\b", 21, "timely", "Las Vegas winter cold snap: real Jan-Mar desert temps vs Miami & Sedona", ["las-vegas", "sedona", "miami"], 15, 8),
    (r"\b(detty december)\b", 23, "evergreen", "West Africa & Cape Town winter festival travel costs & safety planning", ["cape-town", "morocco", "kenya"], 17, 8),
    (r"\b(boeing 777|worldliner|long.*flight)\b", 18, "evergreen", "Ultra-long-haul 2027 flights: best stopover hubs & jet-lag-friendly routes", ["singapore", "dubai", "qatar", "sydney"], 15, 8),
    (r"\b(supertähdet karttavat suomea|residenssi-malli)\b", 19, "evergreen", "Concert tourism from Finland in 2027: Stockholm, London & Berlin trip budgets", ["london", "berlin", "sweden"], 16, 8),
    (r"\b(canada.*pr|加拿大 永久 居民|回流)\b", 20, "evergreen", "Hong Kong to Canada (Toronto & Vancouver) 2027 visiting & cost comparison", ["toronto", "vancouver", "banff"], 15, 8),
]


def volume_score(vol_num: int, is_multi_geo: bool = False) -> int:
    if vol_num >= 1_000_000:
        pts = 20
    elif vol_num >= 100_000:
        pts = 18
    elif vol_num >= 20_000:
        pts = 16
    elif vol_num >= 10_000:
        pts = 14
    elif vol_num >= 5_000:
        pts = 12
    elif vol_num >= 2_000:
        pts = 10
    elif vol_num >= 1_000:
        pts = 8
    elif vol_num >= 500:
        pts = 6
    elif vol_num >= 200:
        pts = 5
    else:
        pts = 4
    if is_multi_geo:
        pts = min(20, pts + 2)
    return pts


def lifespan_score(cls: str) -> int:
    return {"evergreen": 19, "timely": 12, "ephemeral": 3}.get(cls, 5)


def score_candidate(item: dict, is_multi_geo: bool = False) -> dict:
    q = (item.get("query") or "").strip()
    q_low = q.lower()
    title = (item.get("news_title") or "").strip()
    combined = f"{q} {title}"
    vol_num = int(item.get("volume_num") or 0)
    v_pts = volume_score(vol_num, is_multi_geo=is_multi_geo)

    # Hard Kill 1: Generic single-word / zero-travel-intent phrase
    if q_low in GENERIC_NO_INTENT_EXACT:
        # Exception: HBO paired explicitly with Harry Potter headline still fails as bare "hbo"
        # unless promoted via the named "harry potter tv series" global phrase
        return {
            **item,
            "editorial_decision": "KILL",
            "kill_reason": f"Feature 1 (Generic/No Travel Intent): bare phrase '{q}' lacks explicit travel decision modifier",
            "scores": {"volume": v_pts, "intent": 5, "serp": 4, "lifespan": 3, "dest_fit": 2, "ymyl_penalty": 0},
            "total_score": v_pts + 14,
            "lifespan_class": "ephemeral",
        }

    # Hard Kill 2: Live sports score / routine match with no upcoming travel fixture
    if LIVE_SCORE_OR_ROUTINE_SPORT_RE.search(combined) and "play-off venue" not in combined.lower() and "dubai card" not in combined.lower():
        return {
            **item,
            "editorial_decision": "KILL",
            "kill_reason": "Feature 2 & 5 (SERP Owned by Live Scores / Zero Upcoming Ticket Travel Window)",
            "scores": {"volume": v_pts, "intent": 6, "serp": 3, "lifespan": 2, "dest_fit": 2, "ymyl_penalty": 0},
            "total_score": v_pts + 13,
            "lifespan_class": "ephemeral",
        }

    # Hard Kill 3: Forced YMYL (cyberattack, defence drone ban, bank cash run, military strikes, crime)
    if FORCED_YMYL_KILL_RE.search(combined):
        return {
            **item,
            "editorial_decision": "KILL",
            "kill_reason": "Feature 6 (YMYL Risk Filter): finance/cyber/military/tragedy news with forced or high-risk travel angle",
            "scores": {"volume": v_pts, "intent": 10, "serp": 5, "lifespan": 5, "dest_fit": 3, "ymyl_penalty": -10},
            "total_score": max(0, v_pts + 13),
            "lifespan_class": "ephemeral",
        }

    # Match against validated travel-decision patterns
    for pat, intent_pts, life_cls, angle, cards, serp_pts, dest_pts in STRONG_TRAVEL_DECISION_PATTERNS:
        if re.search(pat, combined, re.I):
            life_pts = lifespan_score(life_cls)
            ymyl_pen = -10 if re.search(r"\b(gulf conflict|mers|коронавирус|warnstufe rot|crans-montana)\b", combined, re.I) else 0
            total = max(0, min(100, v_pts + intent_pts + serp_pts + life_pts + dest_pts + ymyl_pen))
            decision = "APPROVE" if (intent_pts >= MIN_TRAVEL_INTENT and total >= PUBLISH_THRESHOLD) else "KILL"
            kill_reason = "" if decision == "APPROVE" else f"Total score {total} < {PUBLISH_THRESHOLD} threshold (or YMYL penalty {ymyl_pen})"
            return {
                **item,
                "editorial_decision": decision,
                "kill_reason": kill_reason,
                "travel_angle": angle,
                "suggested_cards": cards,
                "lifespan_class": life_cls,
                "scores": {
                    "volume": v_pts,
                    "intent": intent_pts,
                    "serp": serp_pts,
                    "lifespan": life_pts,
                    "dest_fit": dest_pts,
                    "ymyl_penalty": ymyl_pen,
                },
                "total_score": total,
            }

    return {
        **item,
        "editorial_decision": "KILL",
        "kill_reason": "Feature 1 (Travel Intent < 15): no verified travel booking/logistics decision intent",
        "scores": {"volume": v_pts, "intent": 6, "serp": 6, "lifespan": 4, "dest_fit": 2, "ymyl_penalty": 0},
        "total_score": v_pts + 18,
        "lifespan_class": "ephemeral",
    }


def main():
    parser = argparse.ArgumentParser(description="Score live Google Trends pool with 100-Point Editorial Rubric.")
    parser.add_argument("--pool", required=True, help="Path to trend_pool_*.json from fetch_google_trends.py")
    parser.add_argument("--ceiling", type=int, default=20, help="Flexible quota ceiling (default: 20)")
    parser.add_argument("--out", default="", help="Optional output JSON path")
    args = parser.parse_args()

    pool = json.loads(Path(args.pool).read_text(encoding="utf-8"))
    raw_items = []
    q_geos: dict[str, set[str]] = {}
    for g in pool.get("per_geo_results", []):
        geo = g.get("geo")
        tier = g.get("tier", 3)
        for it in g.get("items", []):
            ic = dict(it)
            ic["geo"] = geo
            ic["tier"] = tier
            raw_items.append(ic)
            q_geos.setdefault((ic.get("query") or "").lower().strip(), set()).add(geo)

    approved = []
    killed = []
    for it in raw_items:
        q_low = (it.get("query") or "").lower().strip()
        is_multi = len(q_geos.get(q_low, set())) >= 2
        scored = score_candidate(it, is_multi_geo=is_multi)
        if scored["editorial_decision"] == "APPROVE":
            approved.append(scored)
        else:
            killed.append(scored)

    approved.sort(key=lambda x: (-x["total_score"], x["tier"], -x.get("volume_num", 0)))
    killed.sort(key=lambda x: (-x.get("volume_num", 0), -x["total_score"]))

    # Enforce max 20% ephemeral cap inside selected ceiling
    max_eph = int(args.ceiling * MAX_EPHEMERAL_SHARE)
    selected = []
    eph_used = 0
    for cand in approved:
        if len(selected) >= args.ceiling:
            break
        if cand["lifespan_class"] == "ephemeral":
            if eph_used >= max_eph:
                continue
            eph_used += 1
        selected.append(cand)

    print(f"=== 100-POINT EDITORIAL FILTER REPORT (Threshold >= {PUBLISH_THRESHOLD} | Ceiling = {args.ceiling}) ===")
    print(f"Raw trends scanned: {len(raw_items)} | APPROVED (>= {PUBLISH_THRESHOLD}): {len(approved)} | KILLED: {len(killed)}")
    print(f"Selected within ceiling: {len(selected)} (Ephemeral: {eph_used}/{max_eph} max)\n")

    print("--- TOP APPROVED CANDIDATES ---")
    for idx, c in enumerate(selected[:40], start=1):
        sc = c["scores"]
        print(
            f"  #{idx:02d} [{c['total_score']:>2}/100] [{c['lifespan_class'].upper():9}] [T{c['tier']}:{c['geo']}] "
            f"{c['query']} ({c['volume']}) | V={sc['volume']} I={sc['intent']} S={sc['serp']} L={sc['lifespan']} D={sc['dest_fit']} Y={sc['ymyl_penalty']}"
        )
        print(f"       Angle: {c.get('travel_angle')} | Cards: {c.get('suggested_cards')}")

    print("\n--- TOP HIGH-VOLUME KILLED TRENDS (AUDIT PROOF) ---")
    seen_k = set()
    shown = 0
    for k in killed:
        key = (k["geo"], k["query"].lower())
        if key in seen_k:
            continue
        seen_k.add(key)
        print(f"  [KILL {k['total_score']:>2}/100] [T{k['tier']}:{k['geo']}] {k['query']} ({k['volume']}) -> {k['kill_reason']}")
        shown += 1
        if shown >= 20:
            break

    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(
            json.dumps(
                {
                    "threshold": PUBLISH_THRESHOLD,
                    "ceiling": args.ceiling,
                    "raw_scanned": len(raw_items),
                    "approved_count": len(approved),
                    "killed_count": len(killed),
                    "selected": selected,
                    "approved_all": approved,
                    "top_killed": killed[:60],
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )
        print(f"\nSaved editorial scoring report to {out_p}")


if __name__ == "__main__":
    main()
