#!/usr/bin/env python3
r"""
41-Rule Automated Validator for Goploraa Journal Markdown Briefings.
Enforces:
- Rules 2 & 3 (Validator-only): Zero em-dashes (—), zero escaped \$, zero banned AI cliches
  across EN, ES, FR, DE, IT, PT, and NL with exact line numbers
- Rule 5 & 16: Live ::destination[] and relatedDestinations slug check against Goploraa API
- Rule 16: Broken internal link check across static routes, destination routes, and Journal posts
- Rule 19: Sensitive Topic Tone Gate (no hype hooks, private property notice on tribute/filming)
- Rule 20: YMYL & Regulated Topic Gate (official sources, disclaimer, SELAE + responsible play)
- Rule 21: Freshness & Expiry Date (reviewAfter YYYY-MM-DD, flags expired posts for update/noindex)
- Rule 22: Named Author, Reviewer & Corrections Accountability
- Rule 23: Accessibility & Media Check (heroAlt >= 15 chars, descriptive links, heading hierarchy)
- Rule 24: Cross-file Canonical, Reciprocal Hreflang, FAQ Schema & OG Locale validation
- Rules 35-38: Google Discover Eligibility, Image Match, Hero Reuse Cap & Daily Cap
- Rule 39: Mandatory Itinerary Inclusion (3d+5d links, >=5 internal links, descriptive anchors)
- Rule 41: Cross-Skill UX / Media Gate reading single-source thresholds from
  ux-ui-skill/references/audit_rules_and_thresholds.json (FAILS on threshold conflict)

Usage:
  python validate_journal_post.py <path-or-glob-to-md-file> [...]
"""

from datetime import date, datetime, timedelta
import glob
import json
import os
from pathlib import Path
import re
import sys
import urllib.request

VALID_PILLARS = {
    "trending-now",
    "where-and-when",
    "real-budgets",
    "head-to-head",
    "visa-and-logistics",
    "culture-film-sport",
}
VALID_TREND_WINDOWS = {"4h", "24h", "48h", "7d", "multi"}
VALID_YMYL = {"none", "health", "visa", "lottery", "finance", "safety"}

DEATH_DISASTER_KEYWORDS = (
    "passed away",
    "died at",
    "dies at",
    "in memory of",
    "en mémoire de",
    "décédé",
    "falleció",
    "outbreak",
    "salmonella",
    "avalanche",
    "alud",
    "earthquake",
)

PRIMARY_NEWS_SOURCES = (
    "bbc",
    "reuters",
    "associated press",
    "ap news",
    "new york times",
    "nyt",
    "family",
    "spokesperson",
    "official",
    "gov.uk",
    "ukhsa",
    "fsa",
    "aemet",
    "who.int",
    "chp.gov.hk",
    "selae",
)

LOCALE_OG_MAP = {
    "en": "en_US",
    "es": "es_ES",
    "de": "de_DE",
    "fr": "fr_FR",
    "nl": "nl_NL",
    "da": "da_DK",
    "fi": "fi_FI",
    "no": "nb_NO",
    "sv": "sv_SE",
    "it": "it_IT",
    "ja": "ja_JP",
    "ko": "ko_KR",
    "zh": "zh_HK",
    "is": "is_IS",
    "pt": "pt_PT",
    "he": "he_IL",
    "ar": "ar_AE",
}

REQUIRED_FIELDS = [
    "slug",
    "title",
    "subtitle",
    "excerpt",
    "pillar",
    "publishedAt",
    "updatedAt",
    "reviewAfter",
    "author",
    "reviewer",
    "heroImage",
    "heroAlt",
    "verdictSummary",
    "verdictBullets",
    "relatedDestinations",
    "faq",
]

# Rule 3: Multilingual banned AI cliches (checked with exact line numbers)
BANNED_CLICHES_BY_LANG = {
    "en": [
        "nestled",
        "tapestry",
        "hidden gem",
        "hidden gems",
        "bustling",
        "delve",
        "vibrant culture",
        "unforgettable journey",
        "breathtaking",
        "testament to",
        "embark on",
        "in conclusion",
        "game-changer",
        "a plethora of",
    ],
    "es": [
        "joya escondida",
        "joya oculta",
        "enclavado",
        "tapiz cultural",
        "viaje inolvidable",
        "en conclusión",
        "bullicioso",
        "un sinfín de",
    ],
    "fr": [
        "joyau caché",
        "pépite cachée",
        "nichée au cœur",
        "niché au cœur",
        "tapisserie culturelle",
        "voyage inoubliable",
        "en conclusion",
        "à couper le souffle",
        "pléthore de",
    ],
    "de": [
        "verstecktes juwel",
        "geheimtipp der extraklasse",
        "eingebettet in",
        "unvergessliche reise",
        "atemberaubende schönheit",
        "zusammenfassend lässt sich sagen",
        "eine fülle von",
    ],
    "it": [
        "gioiello nascosto",
        "perla nascosta",
        "incastonato",
        "viaggio indimenticabile",
        "mozzafiato",
        "in conclusione",
        "una pletora di",
    ],
    "pt": [
        "joia escondida",
        "tesouro escondido",
        "aninhado",
        "viagem inesquecível",
        "de tirar o fôlego",
        "em conclusão",
        "uma infinidade de",
    ],
    "nl": [
        "verborgen parel",
        "verborgen juweel",
        "genesteld",
        "onvergetelijke reis",
        "adembenemend",
        "tot slot kunnen we concluderen",
    ],
}

SENSITIVE_HYPE_WORDS = [
    "shocking",
    "epic",
    "insane",
    "unmissable",
    "mind-blowing",
    "crazy deal",
    "bucket-list frenzy",
    "viral frenzy",
]

GENERIC_LINK_TEXTS = {
    "click here",
    "here",
    "read more",
    "link",
    "more",
    "this link",
    "haz clic aquí",
    "aquí",
    "leer más",
    "ver más",
    "cliquez ici",
    "ici",
    "en savoir plus",
    "hier klicken",
    "mehr lesen",
    "clicca qui",
    "clique aqui",
}

GENERIC_ALT_TEXTS = {"image", "photo", "hero", "picture", "banner", "thumbnail", "travel"}

ANONYMOUS_ONLY_AUTHORS = {
    "admin",
    "staff",
    "editorial",
    "goploraa",
    "goploraa editorial desk",
    "mesa editorial goploraa",
}

RTL_LOCALES = {"ar", "he"}

# Common Simplified Chinese travel tokens forbidden in Hong Kong Traditional Chinese (zh-Hant-HK)
SIMPLIFIED_ZH_TOKENS = [
    "旅游",
    "签证",
    "预算",
    "机票",
    "经济",
    "价格",
    "免费",
    "出发",
    "时间",
    "费用",
    "机场",
    "岛屿",
    "汇率",
    "热门",
]

MAX_EXPIRED_POSTS_CAP = 30
MAX_POSTS_PER_LOCALE_PER_DAY = 3
MAX_POSTS_PER_GROUP_PER_DAY = 5


def load_shared_ux_thresholds() -> tuple[dict, list[str]]:
    """
    Rule 41 / UX Feature #109 (Single Source of Truth):
    Load ux-ui-skill/references/audit_rules_and_thresholds.json and verify zero numeric conflicts
    against goploraa-journal-desk/references/daily_quota_rules.json.
    """
    skills_root = Path(__file__).resolve().parents[2]
    ux_json_path = skills_root / "ux-ui-skill" / "references" / "audit_rules_and_thresholds.json"
    journal_json_path = skills_root / "goploraa-journal-desk" / "references" / "daily_quota_rules.json"
    conflicts: list[str] = []

    if not ux_json_path.exists():
        conflicts.append(
            f"[Rule 41/Shared Thresholds] Missing single-source UX thresholds file: {ux_json_path}"
        )
        return {}, conflicts

    try:
        ux_data = json.loads(ux_json_path.read_text(encoding="utf-8"))
    except Exception as exc:
        conflicts.append(f"[Rule 41/Shared Thresholds] Failed to parse {ux_json_path}: {exc}")
        return {}, conflicts

    disc = ux_data.get("discover_and_journal", {})
    imgs = ux_data.get("media_budgets", {}).get("images", {})
    # Internal consistency checks inside ux-ui-skill JSON
    if imgs.get("hero_discover", {}).get("max_kb") != disc.get("hero_max_kb"):
        conflicts.append(
            f"[Rule 41/Threshold Conflict] UX JSON internal mismatch: media_budgets hero_discover.max_kb="
            f"{imgs.get('hero_discover', {}).get('max_kb')} vs discover_and_journal.hero_max_kb={disc.get('hero_max_kb')}"
        )
    if imgs.get("hero_max_reuse_count") != disc.get("hero_reuse_max"):
        conflicts.append(
            f"[Rule 41/Threshold Conflict] UX JSON internal mismatch: hero_max_reuse_count="
            f"{imgs.get('hero_max_reuse_count')} vs hero_reuse_max={disc.get('hero_reuse_max')}"
        )
    if imgs.get("card", {}).get("max_kb") != disc.get("card_max_kb"):
        conflicts.append(
            f"[Rule 41/Threshold Conflict] UX JSON internal mismatch: card.max_kb="
            f"{imgs.get('card', {}).get('max_kb')} vs card_max_kb={disc.get('card_max_kb')}"
        )

    # Cross-skill conflict checks against journal daily_quota_rules.json
    if journal_json_path.exists():
        try:
            j_data = json.loads(journal_json_path.read_text(encoding="utf-8"))
            hg = j_data.get("hard_guardrails", {})
            j_disc = hg.get("discover_mode_v3_2", {})
            j_r39 = hg.get("itinerary_inclusion_rule_39", {})
            j_r41 = hg.get("ux_media_gate_rule_41", {})
            pairs = [
                ("daily_indexed_cap_hard", disc.get("daily_indexed_cap_hard"), j_disc.get("max_posts_per_day_total")),
                ("hero_reuse_max", disc.get("hero_reuse_max"), j_disc.get("max_hero_reuse_per_drop")),
                ("hero_max_kb", disc.get("hero_max_kb"), j_disc.get("max_hero_kb")),
                ("featured_min_editorial_score", disc.get("featured_min_editorial_score"), j_disc.get("featured_min_editorial_score")),
                ("max_head_to_head_share_pct", disc.get("max_head_to_head_share_pct"), j_disc.get("max_head_to_head_share_pct")),
                ("max_sport_share_pct", disc.get("max_sport_share_pct"), j_disc.get("max_sport_share_pct")),
                ("min_itinerary_links_per_post", disc.get("min_itinerary_links_per_post"), j_r39.get("min_itinerary_links_per_post")),
                ("min_total_internal_links", disc.get("min_total_internal_links"), j_r39.get("min_total_internal_links")),
                ("card_max_kb", disc.get("card_max_kb"), j_r41.get("enforce_media_gate", {}).get("card_max_kb")),
                ("body_text_min_ratio", ux_data.get("accessibility_and_contrast", {}).get("body_text_min_ratio"), j_r41.get("enforce_layout_and_a11y_gate", {}).get("body_contrast_min")),
                ("mobile_tap_target_min_px", ux_data.get("modes", {}).get("mobile_app", {}).get("tap_target_min_px"), j_r41.get("enforce_layout_and_a11y_gate", {}).get("mobile_tap_target_min_px")),
                ("desktop_tap_target_min_px", ux_data.get("modes", {}).get("web_app", {}).get("tap_target_min_px"), j_r41.get("enforce_layout_and_a11y_gate", {}).get("desktop_tap_target_min_px")),
                ("no_dash_visible_copy", ux_data.get("product_decision_overrides", {}).get("no_dash_visible_copy"), j_r41.get("enforce_no_dash_gate", {}).get("mode")),
                ("no_dash_hard_fail", ux_data.get("product_decision_overrides", {}).get("no_dash_hard_fail"), j_r41.get("enforce_no_dash_gate", {}).get("hard_fail")),
            ]
            for label, ux_val, j_val in pairs:
                if j_val is not None and ux_val != j_val:
                    conflicts.append(
                        f"[Rule 41/Threshold Conflict] '{label}' disagrees: ux-ui-skill={ux_val} vs journal={j_val}. Sync both to single source of truth."
                    )

            # Cross-skill conflict check against seo-indexing-skill (Monitoring Owner)
            seo_json_path = skills_root / "seo-indexing-skill" / "references" / "audit_rules_and_thresholds.json"
            if seo_json_path.exists():
                seo_data = json.loads(seo_json_path.read_text(encoding="utf-8"))
                j_seo = hg.get("seo_indexing_gate_and_monitoring", {})
                seo_mon = seo_data.get("monitoring_91_to_100", {})
                if j_seo.get("monitoring_owner") != seo_mon.get("owner"):
                    conflicts.append(
                        f"[Rule 41/SEO Monitoring Conflict] monitoring_owner disagrees: journal={j_seo.get('monitoring_owner')} vs seo={seo_mon.get('owner')}"
                    )
                if j_seo.get("duration_days") != seo_mon.get("duration_days"):
                    conflicts.append(
                        f"[Rule 41/SEO Monitoring Conflict] monitoring duration_days disagrees: journal={j_seo.get('duration_days')} vs seo={seo_mon.get('duration_days')}"
                    )
        except Exception as exc:
            conflicts.append(f"[Rule 41/Shared Thresholds] Failed to parse {journal_json_path}: {exc}")

    return ux_data, conflicts


UX_THRESHOLDS, UX_THRESHOLD_CONFLICTS = load_shared_ux_thresholds()

LEGAL_HYPHEN_PROPER_NAMES = (
    "Timor-Leste",
    "Guinea-Bissau",
    "Baden-Baden",
    "Saint-Tropez",
    "Saint-Malo",
    "Aix-en-Provence",
    "Chamonix-Mont-Blanc",
    "Port-au-Prince",
    "Stratford-upon-Avon",
    "Sainte-Chapelle",
    "Saint-Germain",
    "Mont-Saint-Michel",
    "Ile-de-France",
    "Île-de-France",
    "Côte-d'Azur",
    "Shah-i-Zinda",
    "Gur-e-Amir",
    "Lyabi-Hauz",
    "Bibi-Khanym",
    "Corong-Corong",
    "Al-Ahli",
    "Al-Nassr",
    "Al-Ula",
    "Rolls-Royce",
    "Mercedes-Benz",
    "Coca-Cola",
    "Port-of-Spain",
    "Clermont-Ferrand",
    "Val-d'Isère",
    "Garmisch-Partenkirchen",
)

VISIBLE_FM_SCALAR_KEYS = {
    "title",
    "seotitle",
    "discovertitle",
    "subtitle",
    "excerpt",
    "heroalt",
    "verdictsummary",
    "alertbanner",
    "ymyldisclaimer",
    "authorrole",
}
VISIBLE_FM_BLOCK_KEYS = {"verdictbullets", "faq", "corrections"}
PLAIN_COMPOUND_REWRITES = (
    (r"\bmid-range\b", "midrange"),
    (r"\bwell-known\b", "well known"),
    (r"\bfollow-up\b", "follow up"),
    (r"\bcheck-in\b", "check in"),
    (r"\bpower-bank\b", "power bank"),
    (r"\b60-second\b", "60 second"),
    (r"\breal-cost\b", "real cost"),
    (r"\b(\d+)-day\b", r"\1 day"),
    (r"\b(\d+)-days\b", r"\1 days"),
    (r"\b(\d+)-hour\b", r"\1 hour"),
    (r"\b(\d+)-minute\b", r"\1 minute"),
)


def _strip_functional_dashes(text: str) -> str:
    """Remove functional syntax where dashes are legally required (URLs, code, targets, emails, negatives, proper names)."""
    cleaned = re.sub(r"`[^`]*`", " ", text)
    cleaned = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", cleaned)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = re.sub(r"https?://\S+", " ", cleaned)
    cleaned = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", " ", cleaned)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    for proper in LEGAL_HYPHEN_PROPER_NAMES:
        cleaned = re.sub(re.escape(proper), " ", cleaned, flags=re.I)
    # Negative numbers / minus math (e.g. -5°C, -$12, -3%)
    cleaned = re.sub(r"(?<![A-Za-z0-9])-(?=[$€£¥₩₪]?\d)", " ", cleaned)
    return cleaned


def suggest_no_dash_rewrite(visible_text: str) -> str:
    """Produce a plain-word rewrite suggestion for a visible string containing em/en dash or hyphen."""
    s = visible_text.strip()
    for pat, repl in PLAIN_COMPOUND_REWRITES:
        s = re.sub(pat, repl, s, flags=re.I)
    # Numeric/currency/day ranges: $80-$110, 3-5, Day 1-3
    s = re.sub(r"([$€£¥₩₪]?\d[\d,.]*)\s*[–—-]\s*([$€£¥₩₪]?\d[\d,.]*)", r"\1 to \2", s)
    s = re.sub(r"\s+[—–-]\s+", ", ", s)
    s = s.replace("—", ", ").replace("–", " to ")
    # Remaining word-word hyphens -> space
    s = re.sub(r"(?<=[A-Za-z0-9])-(?=[A-Za-z0-9])", " ", s)
    s = re.sub(r"\s{2,}", " ", s)
    return s


def scan_rule41_visible_dashes(fm_lines: list[str], body: str, body_start_line: int) -> list[tuple[int, str, str, str]]:
    """
    Rule 41 / UX Feature #114 (Absolute Zero Dash Rule):
    Scan visible frontmatter fields + body prose/headings/tables for em dash, en dash, or hyphen.
    Returns list of (line_no, field_or_section, bad_chars, rewrite_suggestion).
    """
    hits: list[tuple[int, str, str, str]] = []

    # 1. Scan visible frontmatter lines (line_no = 1-based file line; fm starts at line 2)
    current_block = ""
    for idx, raw_line in enumerate(fm_lines):
        line_no = idx + 2
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        top_m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", raw_line)
        if top_m and not raw_line.startswith(" "):
            key = top_m.group(1).lower()
            val = top_m.group(2).strip().strip('"').strip("'")
            current_block = key if key in VISIBLE_FM_BLOCK_KEYS else ""
            if key in VISIBLE_FM_SCALAR_KEYS and val:
                cleaned = _strip_functional_dashes(val)
                found = sorted(set(ch for ch in ("—", "–", "-") if ch in cleaned))
                if found:
                    hits.append((line_no, f"frontmatter:{top_m.group(1)}", "".join(found), suggest_no_dash_rewrite(val)))
            continue
        if current_block:
            # Strip YAML list bullet "- " and optional q:/a:/question:/answer: prefix
            val = re.sub(r"^\s*-\s+", "", raw_line)
            val = re.sub(r"^\s*(?:q|a|question|answer):\s*", "", val, flags=re.I).strip().strip('"').strip("'")
            if val:
                cleaned = _strip_functional_dashes(val)
                found = sorted(set(ch for ch in ("—", "–", "-") if ch in cleaned))
                if found:
                    hits.append((line_no, f"frontmatter:{current_block}", "".join(found), suggest_no_dash_rewrite(val)))

    # 2. Scan visible article body lines (skip code fences, hr, table separator rows, ::destination embeds)
    in_code_fence = False
    for offset, raw_line in enumerate(body.split("\n")):
        line_no = body_start_line + offset
        stripped = raw_line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code_fence = not in_code_fence
            continue
        if in_code_fence or not stripped:
            continue
        if re.match(r"^::destinations?\[[^\]]+\]$", stripped):
            continue
        if re.match(r"^[-*_]{3,}$", stripped):
            continue
        # Skip markdown table alignment divider row like | --- | ---: |
        if stripped.startswith("|") and re.match(r"^\|[\s:| -]+\|$", stripped) and "-" in stripped and not re.search(r"[A-Za-z0-9]", stripped):
            continue

        # Strip markdown list bullet marker ("- item") or blockquote prefix ("> - item")
        visible_line = re.sub(r"^(\s*(?:>\s*)?)-\s+", r"\1", raw_line)
        section = "heading" if re.match(r"^#{1,6}\s+", stripped) else ("table" if stripped.startswith("|") else "body")
        cleaned = _strip_functional_dashes(visible_line)
        found = sorted(set(ch for ch in ("—", "–", "-") if ch in cleaned))
        if found:
            snippet = visible_line.strip()[:120]
            hits.append((line_no, section, "".join(found), suggest_no_dash_rewrite(snippet)))

    return hits

STATIC_ROUTES = {
    "/",
    "/explore",
    "/compare",
    "/trip-cost-index",
    "/cost",
    "/best-places",
    "/destinations",
    "/from",
    "/near",
    "/near/me",
    "/itinerary",
    "/things-to-do",
    "/methodology",
    "/about",
    "/disclosure",
    "/contact",
    "/privacy",
    "/terms",
    "/sitemap",
    "/journal",
}


def fetch_valid_slugs():
    try:
        req = urllib.request.Request(
            "https://goploraa.onrender.com/api/destinations",
            headers={"User-Agent": "GoploraaJournalValidator/2.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        dests = data if isinstance(data, list) else data.get("destinations", [])
        return {d["slug"] for d in dests if "slug" in d}
    except Exception as exc:
        print(f"WARN: Could not fetch live slug index ({exc}); skipping live API slug check.")
        return None


def discover_journal_paths(journal_root: Path) -> set[str]:
    paths = {"/journal"}
    for loc in LOCALE_OG_MAP:
        if loc != "en":
            paths.add(f"/{loc}/journal")
    if not journal_root.exists():
        return paths
    for md in journal_root.glob("*.md"):
        if not md.name.startswith("_"):
            paths.add(f"/journal/{md.stem}")
    for sub in journal_root.iterdir():
        if sub.is_dir() and sub.name in LOCALE_OG_MAP and sub.name != "en":
            for md in sub.glob("*.md"):
                if not md.name.startswith("_"):
                    paths.add(f"/{sub.name}/journal/{md.stem}")
    return paths


def get_fm_scalar(fm: str, key: str) -> str:
    m = re.search(rf"^{key}:\s*(.+)$", fm, re.M)
    if not m:
        return ""
    val = m.group(1).strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        val = val[1:-1].replace('\\"', '"')
    return val.strip()


def is_valid_internal_link(href: str, valid_slugs, journal_paths: set[str]) -> bool:
    clean = href.split("#", 1)[0].split("?", 1)[0].rstrip("/") or "/"
    if clean in STATIC_ROUTES or clean in journal_paths:
        return True
    if clean.startswith("/best-places/") or clean.startswith("/from/") or clean.startswith("/near/"):
        return True
    if clean.startswith("/compare/"):
        return True
    if clean.startswith("/itinerary/"):
        return True
    if clean.startswith("/things-to-do/"):
        return True
    if clean.startswith("/destinations/") or clean.startswith("/cost/"):
        slug = clean.split("/", 2)[2]
        if valid_slugs is not None and slug not in valid_slugs:
            return False
        return True
    return False


def validate_file(filepath: str, valid_slugs, journal_paths: set[str], strict_expiry: bool = False, strict_no_dash: bool = False):
    if not os.path.isfile(filepath):
        print(f"FAIL: File not found: {filepath}")
        return 1, None

    with open(filepath, "r", encoding="utf-8") as fh:
        raw = fh.read()

    normalized = raw.replace("\r\n", "\n")
    all_lines = normalized.split("\n")
    errors = []
    warnings = []

    # Rule 2: Em-dash check with exact line numbers
    em_lines = [i + 1 for i, line in enumerate(all_lines) if "\u2014" in line]
    if em_lines:
        errors.append(f"[Rule 2] Em-dash (—) found on line(s): {em_lines}")

    # Rule 2: Escaped dollar sign check with exact line numbers
    esc_lines = [i + 1 for i, line in enumerate(all_lines) if r"\$" in line]
    if esc_lines:
        errors.append(f"[Rule 2] Escaped dollar sign (\\$) found on line(s): {esc_lines}")

    # Frontmatter extraction
    if not normalized.startswith("---\n") or "\n---\n" not in normalized[4:]:
        errors.append("Missing valid YAML frontmatter block (--- ... ---)")
        fm, body, body_start_line = "", normalized, 1
    else:
        end_idx = normalized.index("\n---\n", 4)
        fm = normalized[4:end_idx]
        body = normalized[end_idx + 5 :]
        body_start_line = normalized[: end_idx + 5].count("\n") + 1

    # Detect lang & verify directory-vs-frontmatter reciprocity
    lang_val = (get_fm_scalar(fm, "lang") or "en").lower()
    if lang_val not in LOCALE_OG_MAP:
        errors.append(f"[Rule 24] Invalid lang '{lang_val}'. Must be one of: {sorted(LOCALE_OG_MAP)}")

    parent_name = Path(filepath).parent.name.lower()
    if lang_val == "en" and parent_name != "journal":
        errors.append(f"[Rule 24] English post must live directly under content/journal/, found in '{parent_name}/'.")
    elif lang_val != "en" and parent_name != lang_val:
        errors.append(
            f"[Rule 24] Localized post lang='{lang_val}' must live in content/journal/{lang_val}/, found in '{parent_name}/'."
        )

    # RTL (ar, he) number, currency & bidi safety check
    if lang_val in RTL_LOCALES:
        bidi_ctrl_lines = [
            i + 1
            for i, line in enumerate(all_lines)
            if any(ch in line for ch in ("\u202a", "\u202b", "\u202c", "\u202d", "\u202e"))
        ]
        if bidi_ctrl_lines:
            errors.append(
                f"[Rule 23/RTL] Raw Unicode bidi override control characters found on line(s): {bidi_ctrl_lines}"
            )
        # Catch reversed/broken numeric-currency glue like "₪ 100-" or "$-50"
        broken_rtl_curr = [
            i + 1
            for i, line in enumerate(all_lines)
            if re.search(r"(?:₪|\$|€|£)\s*-\d", line)
        ]
        if broken_rtl_curr:
            errors.append(
                f"[Rule 23/RTL] Malformed RTL currency/number sign on line(s): {broken_rtl_curr}"
            )

    # Traditional Chinese (zh-Hant-HK) guardrail: block Simplified Chinese tokens
    if lang_val == "zh":
        for simp in SIMPLIFIED_ZH_TOKENS:
            hit_lines = [i + 1 for i, line in enumerate(all_lines) if simp in line]
            if hit_lines:
                errors.append(
                    f"[Rule 11/ZH] Simplified Chinese token '{simp}' found in zh-Hant-HK post on line(s): {hit_lines}"
                )

    # Rule 3: Multilingual banned AI cliches with exact line numbers
    cliches_to_check = list(BANNED_CLICHES_BY_LANG.get("en", []))
    if lang_val in BANNED_CLICHES_BY_LANG and lang_val != "en":
        cliches_to_check.extend(BANNED_CLICHES_BY_LANG[lang_val])
    for phrase in cliches_to_check:
        hit_lines = [i + 1 for i, line in enumerate(all_lines) if phrase in line.lower()]
        if hit_lines:
            errors.append(f"[Rule 3] Banned AI cliche '{phrase}' on line(s): {hit_lines}")

    # Required fields
    for field in REQUIRED_FIELDS:
        if not re.search(rf"^{field}:", fm, re.M):
            errors.append(f"Missing required frontmatter field: '{field}'")

    slug_val = get_fm_scalar(fm, "slug")
    expected_slug = os.path.splitext(os.path.basename(filepath))[0]
    if slug_val and slug_val != expected_slug:
        errors.append(f"[Rule 24] Frontmatter slug '{slug_val}' does not match filename '{expected_slug}'")

    pillar_val = get_fm_scalar(fm, "pillar")
    if pillar_val and pillar_val not in VALID_PILLARS:
        errors.append(f"Invalid pillar '{pillar_val}'. Must be one of: {sorted(VALID_PILLARS)}")

    title_val = get_fm_scalar(fm, "title")
    seo_title_val = get_fm_scalar(fm, "seoTitle")
    discover_title_val = get_fm_scalar(fm, "discoverTitle")
    excerpt_val = get_fm_scalar(fm, "excerpt")
    pub_date_val = get_fm_scalar(fm, "publishedAt")
    noindex_val = get_fm_scalar(fm, "noindex").lower() == "true"
    is_discover_v32 = bool(pub_date_val and pub_date_val >= "2026-12-28")
    subtitle_val = get_fm_scalar(fm, "subtitle")
    if seo_title_val and len(seo_title_val) > 68:
        warnings.append(
            f"[Rule 33/v3.1 CTR] seoTitle is {len(seo_title_val)} chars (target <= 55-60 core chars to avoid SERP truncation)."
        )

    # Rule 35 (v3.2 Discover Mode): Answer-First Title, Clickbait Ban & Card Verdicts
    active_discover_title = discover_title_val or seo_title_val or title_val
    if is_discover_v32 and not noindex_val:
        if re.search(r"\b(you won'?t believe|shocking|secret|must see)\b", active_discover_title, re.I):
            errors.append(
                f"[Rule 35/Discover] Clickbait phrase banned in Discover title: '{active_discover_title}'"
            )
        if re.search(r"(trap\?|falle\?|함정\?|罠？|陷阱？)", active_discover_title, re.I):
            errors.append(
                f"[Rule 35/Discover] Mystery-only 'Trap?' title fails Discover answer-first rule: '{active_discover_title}'. State the concrete rule/answer directly."
            )
        if re.search(r"\b(scam trap|deadline)\b", active_discover_title, re.I):
            first_100 = " ".join(re.findall(r"\S+", body)[:100])
            if not re.search(r"\b(202[67]|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\d{1,2}\.\d{1,2}|\d{4}-\d{2}-\d{2})\b", f"{excerpt_val} {first_100}", re.I):
                errors.append(
                    "[Rule 35/Discover] Title uses 'Scam Trap'/'Deadline' without exact date/answer in excerpt & first 100 words."
                )
        if not re.search(r"^verdictBullets:\s*\n\s+- ", fm, re.M):
            errors.append("[Rule 35/Discover] Card excerpt requires at least 1 verdictBullet in frontmatter.")

    # Rule 8 / Global Trend / Pillar Rule:
    # Trending Now posts (or posts tagged "Trending Now" via Global Trend Expansion)
    # carry verified Trend Proof fields (single or merged multi-geo/window).
    trend_phrase = get_fm_scalar(fm, "trendPhrase")
    trend_geo = get_fm_scalar(fm, "trendGeo")
    trend_window = get_fm_scalar(fm, "trendWindow")
    trend_volume = get_fm_scalar(fm, "trendVolume")
    trend_source = get_fm_scalar(fm, "trendSource")
    tags_m = re.search(r"^tags:\s*\[([^\]]+)\]", fm, re.M)
    tags_list = (
        [s.strip().strip('"').strip("'").lower() for s in tags_m.group(1).split(",") if s.strip()]
        if tags_m
        else []
    )
    has_trending_tag = any(t in ("trending now", "trending-now") for t in tags_list)

    if pillar_val == "trending-now" or has_trending_tag:
        missing_tp = [
            name
            for name, val in (
                ("trendPhrase", trend_phrase),
                ("trendGeo", trend_geo),
                ("trendWindow", trend_window),
                ("trendVolume", trend_volume),
                ("trendSource", trend_source),
            )
            if not val
        ]
        if missing_tp:
            errors.append(
                f"[Rule 8/Trending Now] pillar='{pillar_val}' (or Trending Now tag) requires Trend Proof fields: {missing_tp}"
            )
        if trend_window:
            win_tokens = [w.strip() for w in re.split(r"[+,/\s]+", trend_window) if w.strip()]
            bad_wins = [w for w in win_tokens if w not in VALID_TREND_WINDOWS]
            if bad_wins:
                errors.append(
                    f"[Rule 8/Trending Now] Invalid trendWindow '{trend_window}' (invalid token(s): {bad_wins}). Allowed: 4h, 24h, 48h, 7d (or combined like 7d+24h+48h)."
                )
        if trend_phrase:
            first_100_words = " ".join(re.findall(r"\S+", body)[:100])
            haystack = f"{title_val} {first_100_words}".lower()
            if trend_phrase.lower() not in haystack:
                errors.append(
                    f"[Rule 8/Trending Now] Exact trendPhrase '{trend_phrase}' must appear in title or first 100 words of the body."
                )
    author_val = get_fm_scalar(fm, "author")
    reviewer_val = get_fm_scalar(fm, "reviewer")
    review_after_val = get_fm_scalar(fm, "reviewAfter")
    noindex_val = get_fm_scalar(fm, "noindex").lower() == "true"
    sensitive_val = get_fm_scalar(fm, "sensitiveTopic").lower() == "true"

    # Rule 41 / SEO Indexing Thin-Post Gate: indexable posts must never contain boilerplate placeholder text
    if not noindex_val and "use the headline as your trip brief" in raw.lower():
        errors.append(
            "[Rule 41/SEO Thin Post] Indexable post contains boilerplate placeholder ('Use the headline as your trip brief'). Rewrite with verified facts + real costs or set noindex: true."
        )
    ymyl_cat = (get_fm_scalar(fm, "ymylCategory") or "none").lower()
    ymyl_disc = get_fm_scalar(fm, "ymylDisclaimer")
    claim_deadline = get_fm_scalar(fm, "claimDeadline")
    translation_group = get_fm_scalar(fm, "translationGroup")
    hero_url = get_fm_scalar(fm, "heroImage")
    hero_alt = get_fm_scalar(fm, "heroAlt")

    # Rule 22: Author & Reviewer accountability
    if author_val.lower() in ANONYMOUS_ONLY_AUTHORS:
        errors.append(
            f"[Rule 22] Author '{author_val}' is anonymous. Include a named human editor/author."
        )
    if reviewer_val and len(reviewer_val) < 4:
        errors.append("[Rule 22] Reviewer field must contain a named human reviewer.")

    # Rule 21 & 29: Freshness, Expiry Date & 72-Hour Expiry Debt Check
    is_expired = False
    is_expiring_72h = False
    if review_after_val:
        try:
            review_dt = datetime.strptime(review_after_val, "%Y-%m-%d").date()
            if review_dt < date.today() and not noindex_val:
                is_expired = True
                msg = f"[Rule 21] Post expired past reviewAfter ({review_after_val}). Refresh data or set noindex: true."
                if strict_expiry:
                    errors.append(msg)
                else:
                    warnings.append(msg)
            elif review_dt <= date.today() + timedelta(days=3) and not noindex_val:
                is_expiring_72h = True
        except ValueError:
            errors.append(f"[Rule 21] Invalid reviewAfter date '{review_after_val}' (expected YYYY-MM-DD).")

    # Rule 26-32: Optional Editorial Rubric & Lifespan Class validation
    editorial_score_raw = get_fm_scalar(fm, "editorialScore")
    lifespan_class = get_fm_scalar(fm, "lifespanClass").lower()
    if editorial_score_raw:
        try:
            sc_num = int(float(editorial_score_raw))
            if sc_num < 65 and not noindex_val:
                errors.append(f"[Rule 26-32] editorialScore {sc_num} is below publish threshold 65/100.")
        except ValueError:
            errors.append(f"[Rule 26-32] Invalid editorialScore '{editorial_score_raw}' (expected integer 0-100).")
    if lifespan_class and lifespan_class not in {"evergreen", "timely", "ephemeral"}:
        errors.append(f"[Rule 28] Invalid lifespanClass '{lifespan_class}' (allowed: evergreen, timely, ephemeral).")

    # Rule 19: Sensitive Topic Tone Gate (+ Global Death/Disaster Checks)
    if sensitive_val:
        title_sub_lower = f"{title_val} {subtitle_val}".lower()
        for hype in SENSITIVE_HYPE_WORDS:
            if hype in title_sub_lower:
                errors.append(f"[Rule 19] Sensitive topic contains hype wording '{hype}' in title/subtitle.")
        if any(k in normalized.lower() for k in ("eastwood", "tribute", "filming location", "lieux de tournage")):
            if not any(
                k in body.lower()
                for k in ("not visitable", "private property", "ne se visitent pas", "propriétés privées", "private residences")
            ):
                errors.append(
                    "[Rule 19] Tribute/filming post must explicitly state that private homes/ranches are NOT visitable."
                )
        # Death/disaster primary source & 72h freshness review check
        if any(k in normalized.lower() for k in DEATH_DISASTER_KEYWORDS):
            sources_text = f"{fm} {trend_source}".lower()
            if "tiktok" in sources_text and not any(p in sources_text for p in PRIMARY_NEWS_SOURCES):
                errors.append(
                    "[Rule 19/Global Sensitive] Death/disaster trend cannot rely on TikTok; verify from primary source (family spokesperson, BBC, Reuters, AP, or official statement)."
                )
            pub_val = get_fm_scalar(fm, "publishedAt")
            upd_val = get_fm_scalar(fm, "updatedAt")
            is_refreshed_evergreen = bool(upd_val and pub_val and upd_val > pub_val and lifespan_class == "evergreen")
            if pub_val and review_after_val and not is_refreshed_evergreen:
                try:
                    pub_dt = datetime.strptime(pub_val, "%Y-%m-%d").date()
                    rev_dt = datetime.strptime(review_after_val, "%Y-%m-%d").date()
                    if (rev_dt - pub_dt).days > 3 and "global-trend" in tags_list:
                        errors.append(
                            f"[Rule 19/Global Sensitive] New death/disaster global trend must set reviewAfter within 72 hours of publishedAt (found {(rev_dt - pub_dt).days} days)."
                        )
                except ValueError:
                    pass

    # Rule 20: YMYL & Regulated Topic Gate
    if ymyl_cat not in VALID_YMYL:
        errors.append(f"[Rule 20] Invalid ymylCategory '{ymyl_cat}'. Must be one of: {sorted(VALID_YMYL)}")
    if ymyl_cat != "none":
        if not ymyl_disc or len(ymyl_disc) < 30:
            errors.append(f"[Rule 20] ymylCategory='{ymyl_cat}' requires a plain-language ymylDisclaimer.")
        if not re.search(r"^sources:\s*\n\s+- ", fm, re.M):
            errors.append(f"[Rule 20] ymylCategory='{ymyl_cat}' requires official sources in frontmatter.")
        if ymyl_cat == "lottery":
            if not claim_deadline:
                errors.append("[Rule 20] Lottery post requires claimDeadline in frontmatter.")
            if "selae" not in normalized.lower() and "loteriasyapuestas.es" not in normalized.lower():
                errors.append("[Rule 20] Lottery post must reference official SELAE (loteriasyapuestas.es).")
            if not any(w in normalized.lower() for w in ("responsab", "18+", "+18")):
                errors.append("[Rule 20] Lottery post must include responsible play wording (18+ / responsable).")

    # Rule 23 & Rule 41: Accessibility & UX Media Gate (driven by shared UX thresholds JSON)
    ux_imgs = UX_THRESHOLDS.get("media_budgets", {}).get("images", {})
    ux_disc = UX_THRESHOLDS.get("discover_and_journal", {})
    alt_min_chars = int(ux_imgs.get("alt_min_chars", 15))
    title_max_width = int(ux_disc.get("title_max_visual_width", 60))

    if hero_url and not (
        hero_url.startswith("https://images.goploraa.com/")
        or hero_url.startswith("https://images.unsplash.com/")
    ):
        warnings.append(f"heroImage is not on images.goploraa.com or images.unsplash.com: {hero_url}")

    if not hero_alt or len(hero_alt) < alt_min_chars or hero_alt.lower() in GENERIC_ALT_TEXTS:
        errors.append(
            f"[Rule 23/41] heroAlt must be descriptive (>= {alt_min_chars} chars, non-generic). Found: '{hero_alt}'"
        )

    # Rule 41 UX / Media Gate checks on >= 2026-12-28 indexed posts
    og_image_val = get_fm_scalar(fm, "ogImage")
    if is_discover_v32 and not noindex_val:
        if hero_url.lower().endswith(".gif"):
            errors.append(f"[Rule 41/UX Media Gate] GIF hero is BANNED (use 1280x720 WebP): '{hero_url}'")
        if hero_url.lower().endswith(".png"):
            errors.append(f"[Rule 41/UX Media Gate] PNG photo hero is BANNED (convert to 1280x720 WebP < 200KB): '{hero_url}'")
        if og_image_val and og_image_val.lower().endswith(".webp"):
            errors.append(f"[Rule 41/UX Media Gate] ogImage must be 1280x720 JPG (NEVER WebP OG): '{og_image_val}'")
        if not (discover_title_val or seo_title_val):
            errors.append("[Rule 41/Card Gate] Missing seoTitle/discoverTitle — card title must use discoverTitle || seoTitle, never duplicate verbose H1.")
        if seo_title_val and len(seo_title_val) > title_max_width + 8:
            warnings.append(
                f"[Rule 41/Title Width] seoTitle is {len(seo_title_val)} chars (shared UX/Discover target <= {title_max_width})."
            )
        # Body media hygiene: ban GIFs and photographic PNGs; enforce WebM+MP4+poster+captions on <video>
        for m_img in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", body):
            img_alt_inline, img_src_inline = m_img.group(1).strip(), m_img.group(2).strip()
            src_clean = img_src_inline.split("?")[0].lower()
            if src_clean.endswith(".gif"):
                errors.append(f"[Rule 41/UX Media Gate] Banned GIF in article body: '{img_src_inline}' (use WebP/WebM).")
            if src_clean.endswith(".png") and not any(k in src_clean for k in ("/logo", "/icon", "/diagram", "/chart")):
                errors.append(f"[Rule 41/UX Media Gate] Banned PNG photo in article body: '{img_src_inline}' (convert to WebP).")
            if len(img_alt_inline) < alt_min_chars:
                errors.append(f"[Rule 41/A11y Gate] Inline image alt too short (< {alt_min_chars} chars): '{img_alt_inline}'")
        for m_vid in re.finditer(r"<video\b[^>]*>.*?</video>", body, re.I | re.S):
            vblock = m_vid.group(0)
            vlow = vblock.lower()
            if ".webm" not in vlow or ".mp4" not in vlow:
                errors.append("[Rule 41/UX Video Gate] <video> must provide BOTH WebM and MP4 (iOS fallback) sources.")
            if "poster=" not in vlow or ".webp" not in vlow:
                errors.append("[Rule 41/UX Video Gate] <video> must set a 1280x720 WebP poster attribute.")
            if "autoplay" in vlow and ("muted" not in vlow or "playsinline" not in vlow):
                errors.append("[Rule 41/UX Video Gate] Autoplay <video> must include muted and playsinline.")
            if "autoplay" not in vlow and "<track" not in vlow:
                errors.append("[Rule 41/UX Video Gate] Speech/demo <video> must include <track kind=\"captions\"> (.vtt/.srt).")

    # Rule 41 / UX Feature #114: Absolute Zero Dash Rule (HARD FAIL, no warning level)
    no_dash_mode = UX_THRESHOLDS.get("product_decision_overrides", {}).get("no_dash_visible_copy", "absolute")
    if no_dash_mode == "absolute" and ((is_discover_v32 and not noindex_val) or strict_no_dash):
        dash_hits = scan_rule41_visible_dashes(fm.split("\n"), body, body_start_line)
        for d_line, d_sec, d_chars, d_rewrite in dash_hits:
            errors.append(
                f"[Rule 41/UX #114 No Dash] Line {d_line} ({d_sec}) contains banned visible dash '{d_chars}'. "
                f"Rewrite suggestion: {d_rewrite}"
            )

    # Heading order check in body (no H1 in body, no skipped levels H2 -> H4)
    prev_level = 1
    for offset, line in enumerate(body.split("\n")):
        h_match = re.match(r"^(#{1,6})\s+(.+)$", line.strip())
        if h_match:
            level = len(h_match.group(1))
            line_no = body_start_line + offset
            if level == 1:
                errors.append(f"[Rule 23] H1 heading found inside article body on line {line_no} (use H2/H3).")
            elif level > prev_level + 1:
                errors.append(
                    f"[Rule 23] Skipped heading level (H{prev_level} -> H{level}) on line {line_no}."
                )
            prev_level = level

    # Descriptive link text + internal link validation
    internal_links = []
    itinerary_links = []
    for offset, line in enumerate(body.split("\n")):
        line_no = body_start_line + offset
        for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", line):
            link_text = m.group(1).strip()
            href = m.group(2).strip()
            if link_text.lower() in GENERIC_LINK_TEXTS:
                errors.append(
                    f"[Rule 23] Non-descriptive anchor text '[{link_text}]' on line {line_no}."
                )
            if href.startswith("/"):
                internal_links.append(href)
                if not is_valid_internal_link(href, valid_slugs, journal_paths):
                    errors.append(f"[Rule 16] Broken internal link '{href}' on line {line_no}.")
                it_m = re.match(r"^/itinerary/([a-z0-9-]+)-(3|5)-days/?$", href)
                if it_m:
                    itinerary_links.append((it_m.group(1), int(it_m.group(2)), link_text, line_no))

    if len(internal_links) < 4:
        warnings.append(f"Only {len(internal_links)} internal links found (target at least 4).")

    # Rule 37 (v3.2 Discover Mode): >=3 internal links + >=1 hub/pillar link
    hub_prefixes = ("/journal", "/trip-cost-index", "/compare", "/explore", "/best-places")
    hub_links = [
        h for h in internal_links
        if any(h == p or h.startswith(p + "/") for p in hub_prefixes)
        or re.match(r"^/[a-z]{2}/journal(?:/|$)", h)
    ]
    if is_discover_v32 and not noindex_val:
        if len(internal_links) < 3:
            errors.append(f"[Rule 37/Discover] Found {len(internal_links)} internal links (minimum 3 required for topical cluster).")
        if len(hub_links) < 1:
            errors.append("[Rule 37/Discover] Missing required hub/pillar link (link to /journal, /trip-cost-index, /compare, /explore, or /best-places).")
        if not reviewer_val:
            errors.append("[Rule 35/Discover E-E-A-T] Named reviewer is required on Discover-eligible posts.")
        if not hero_url or not hero_url.lower().endswith(".webp"):
            errors.append(f"[Rule 36/Discover Image] heroImage must be a high-res .webp URL. Found: '{hero_url}'")

    # Rule 24: FAQ schema completeness check
    faq_q_count = len(re.findall(r"^\s+-\s*(?:q|question):\s*.+$", fm, re.M))
    faq_a_count = len(re.findall(r"^\s+(?:a|answer):\s*.+$", fm, re.M))
    if faq_q_count == 0 or faq_q_count != faq_a_count:
        errors.append(
            f"[Rule 24] Invalid FAQ block: {faq_q_count} question(s) vs {faq_a_count} answer(s)."
        )

    # Rule 5: Live destination embed & relatedDestinations slug check
    embed_slugs = []
    for m in re.finditer(r"^::destinations?\[([^\]]+)\]$", body, re.M):
        embed_slugs.extend(s.strip() for s in m.group(1).split(",") if s.strip())

    rel_slugs = []
    rel_m = re.search(r"^relatedDestinations:\s*\[([^\]]+)\]", fm, re.M)
    if rel_m:
        rel_slugs = [s.strip().strip('"').strip("'") for s in rel_m.group(1).split(",") if s.strip()]

    if not embed_slugs:
        warnings.append("[Rule 5] No live ::destination[slug] or ::destinations[a,b] embed found in body.")

    if valid_slugs is not None:
        for s in sorted(set(embed_slugs + rel_slugs)):
            if s not in valid_slugs:
                errors.append(f"[Rule 5/16] Unknown Goploraa destination slug: '{s}'")

    # Rule 36 (v3.2 Discover Image Match Gate): hero destination slug must match post places
    hero_slug_m = re.search(r"/destinations/([^/]+)/", hero_url)
    hero_dest_slug = hero_slug_m.group(1).lower() if hero_slug_m else ""
    if is_discover_v32 and not noindex_val and hero_dest_slug:
        allowed_places = set(s.lower() for s in (rel_slugs + embed_slugs))
        if hero_dest_slug not in allowed_places and hero_dest_slug not in (slug_val or expected_slug).lower():
            errors.append(
                f"[Rule 36/Discover Image Match] heroImage place '{hero_dest_slug}' does not match relatedDestinations {sorted(allowed_places)} or slug."
            )

    # Rule 39 (v3.3 Itinerary Inclusion Gate): mandatory for all indexed posts >= 2026-12-28
    min_itin_links = int(UX_THRESHOLDS.get("discover_and_journal", {}).get("min_itinerary_links_per_post", 2))
    min_total_internal = int(UX_THRESHOLDS.get("discover_and_journal", {}).get("min_total_internal_links", 5))
    unique_itin_targets = sorted(set((slug_i, days_i) for slug_i, days_i, _, _ in itinerary_links))
    has_3d = any(days_i == 3 for _, days_i in unique_itin_targets)
    has_5d = any(days_i == 5 for _, days_i in unique_itin_targets)
    allowed_places_r39 = set(s.lower() for s in (rel_slugs + embed_slugs))
    matches_primary_place = any(slug_i in allowed_places_r39 for slug_i, _ in unique_itin_targets)
    if is_discover_v32 and not noindex_val:
        if len(unique_itin_targets) < min_itin_links or not (has_3d and has_5d):
            errors.append(
                f"[Rule 39/Itinerary Inclusion] Found {len(unique_itin_targets)} itinerary link(s) {unique_itin_targets}. "
                f"Require >= {min_itin_links} itinerary links including at least 1x -3-days and 1x -5-days for primary place."
            )
        if unique_itin_targets and allowed_places_r39 and not matches_primary_place:
            errors.append(
                f"[Rule 39/Itinerary Place Match] Itinerary link(s) {unique_itin_targets} do not match relatedDestinations {sorted(allowed_places_r39)}."
            )
        if len(internal_links) < min_total_internal:
            errors.append(
                f"[Rule 39/Internal Links] Found {len(internal_links)} internal links (Rule 39/41 minimum is {min_total_internal}: >=2 itinerary + >=1 hub + >=1 cost/compare + >=1 destination)."
            )
        for slug_i, days_i, anchor_txt, lno in itinerary_links:
            if len(anchor_txt) < 12 or not re.search(r"(\d|3|5)", anchor_txt):
                errors.append(
                    f"[Rule 39/Itinerary Anchor] Non-descriptive itinerary anchor '[{anchor_txt}]' on line {lno} (include place, days, and live cost/day)."
                )

    meta = {
        "file": filepath,
        "slug": slug_val or expected_slug,
        "lang": lang_val,
        "pillar": pillar_val,
        "ogLocale": LOCALE_OG_MAP.get(lang_val, ""),
        "translationGroup": translation_group,
        "publishedAt": get_fm_scalar(fm, "publishedAt"),
        "reviewAfter": review_after_val,
        "expired": is_expired,
        "expiring72h": is_expiring_72h,
        "lifespanClass": lifespan_class,
        "noindex": noindex_val,
        "sensitiveTopic": sensitive_val,
        "ymylCategory": ymyl_cat,
        "heroImage": hero_url,
        "hubLinks": len(hub_links),
        "internalLinks": len(internal_links),
        "itineraryLinks": len(unique_itin_targets),
        "has3d5dItinerary": bool(has_3d and has_5d),
        "hasSeoTitle": bool(seo_title_val),
        "hasDiscoverTitle": bool(discover_title_val),
    }

    print(f"=== Validation Report: [{lang_val}] {os.path.basename(filepath)} ===")
    print(
        f"Live cards: {embed_slugs} | Internal links: {len(internal_links)} | "
        f"FAQ: {faq_q_count} | reviewAfter: {review_after_val or 'MISSING'} | "
        f"YMYL: {ymyl_cat} | Sensitive: {sensitive_val}"
    )
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}")

    if errors:
        print(f"RESULT: FAILED ({len(errors)} error(s))\n")
        return 1, meta

    print("RESULT: PASSED (0 errors)\n")
    return 0, meta


def validate_cross_file_hreflang(metas: list[dict]) -> int:
    """Rule 24 & 25: Verify unique canonicals, reciprocal hreflang, freshness cap, and daily caps."""
    print("=== Rule 24 & 25 Cross-File Reciprocal Hreflang, Freshness Cap & Quota Audit ===")
    errors = []
    warnings = []
    seen_canonicals = {}
    groups: dict[str, list[dict]] = {}
    expired_count = 0
    expiring_72h_count = 0

    for m in metas:
        if not m:
            continue
        if m.get("expired"):
            expired_count += 1
        if m.get("expiring72h"):
            expiring_72h_count += 1
        key = (m["lang"], m["slug"])
        if key in seen_canonicals:
            errors.append(
                f"Duplicate canonical ({m['lang']}/{m['slug']}) in {m['file']} and {seen_canonicals[key]}"
            )
        seen_canonicals[key] = m["file"]
        if m["translationGroup"]:
            groups.setdefault(m["translationGroup"], []).append(m)

    # Rule 25 & 29 Expiry Debt Gate check (expired + expiring within 72h > 30 blocks new drops)
    total_expiry_debt = expired_count + expiring_72h_count
    if total_expiry_debt > MAX_EXPIRED_POSTS_CAP:
        errors.append(
            f"[Rule 29 Expiry Debt Gate] {total_expiry_debt} posts expired or expiring within 72h "
            f"(expired={expired_count}, next72h={expiring_72h_count}; max cap={MAX_EXPIRED_POSTS_CAP}). "
            "Run resolve_expiry_debt.py --apply first."
        )
    else:
        print(
            f"OK: Expiry Debt Gate ({total_expiry_debt}/{MAX_EXPIRED_POSTS_CAP} | "
            f"expired={expired_count}, expiring_72h={expiring_72h_count})"
        )

    # Rule 24 Reciprocity check per translationGroup
    en_recrawl_urls = []
    for grp, items in sorted(groups.items()):
        langs_seen = {}
        for item in items:
            if item["lang"] in langs_seen:
                errors.append(
                    f"[Rule 24] Duplicate lang '{item['lang']}' inside translationGroup '{grp}': {item['slug']} and {langs_seen[item['lang']]}"
                )
            langs_seen[item["lang"]] = item["slug"]
        if len(items) < 2:
            warnings.append(
                f"[Rule 24] Orphan translationGroup '{grp}' has only 1 locale ({list(langs_seen.keys())}); pair a sibling or remove translationGroup."
            )
        else:
            pairs = ", ".join(
                f"{it['lang']}({it['ogLocale']}):/{'' if it['lang']=='en' else it['lang']+'/'}journal/{it['slug']}"
                for it in items
            )
            print(f"OK: translationGroup '{grp}' reciprocal ({len(items)} locales) -> {pairs}")
            if "en" in langs_seen:
                en_recrawl_urls.append(f"https://goploraa.com/journal/{langs_seen['en']}")

    # Rule 36, 38 & 41 (Discover v3.2 + Single-Source UX Thresholds): Daily Cap & Hero Reuse Cap
    daily_cap_hard = int(UX_THRESHOLDS.get("discover_and_journal", {}).get("daily_indexed_cap_hard", 20))
    hero_reuse_max = int(UX_THRESHOLDS.get("discover_and_journal", {}).get("hero_reuse_max", 2))
    by_pub_date: dict[str, list[dict]] = {}
    for m in metas:
        if not m or m.get("noindex"):
            continue
        pdate = (m.get("publishedAt") or "")[:10]
        if pdate >= "2026-12-28":
            by_pub_date.setdefault(pdate, []).append(m)

    for pdate, dposts in sorted(by_pub_date.items()):
        if len(dposts) > daily_cap_hard:
            errors.append(
                f"[Rule 38/41 Discover Anti-Churn Cap] {pdate} has {len(dposts)} indexed posts (max {daily_cap_hard}/day total for Discover)."
            )
        hero_counts: dict[str, list[str]] = {}
        for dp in dposts:
            hu = dp.get("heroImage") or ""
            if hu:
                hero_counts.setdefault(hu, []).append(f"{dp['lang']}/{dp['slug']}")
        reused_over = {u: slugs for u, slugs in hero_counts.items() if len(slugs) > hero_reuse_max}
        if reused_over:
            for u, slugs in reused_over.items():
                errors.append(
                    f"[Rule 36/41 Discover Hero Reuse Cap] {pdate} reuses heroImage '{u}' {len(slugs)} times (max {hero_reuse_max} per drop): {slugs}"
                )
        else:
            max_reuse = max((len(v) for v in hero_counts.values()), default=0)
            print(
                f"OK: Discover v3.2 + Rule 39/41 [{pdate}] Daily Cap={len(dposts)}/{daily_cap_hard} | "
                f"Max Hero Reuse={max_reuse}/{hero_reuse_max} | Itinerary 3d+5d={sum(1 for dp in dposts if dp.get('has3d5dItinerary'))}/{len(dposts)} | Hub Links OK"
            )

    # Rule 39 Corpus-Wide Itinerary Inclusion Summary
    indexed_metas = [m for m in metas if m and not m.get("noindex")]
    with_itin = sum(1 for m in indexed_metas if m.get("itineraryLinks", 0) >= 2)
    print(
        f"INFO: Rule 39 Corpus Itinerary Coverage: {with_itin}/{len(indexed_metas)} indexed posts "
        f"have >=2 markdown itinerary links (all {len(indexed_metas)} render live API Itinerary Box in template)."
    )

    if en_recrawl_urls:
        print("INFO: Paired EN URLs to include in IndexNow recrawl ping (--with-siblings):")
        for u in sorted(set(en_recrawl_urls)):
            print(f"  - {u}")

    for w in warnings:
        print(f"WARN: {w}")

    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        print(f"CROSS-FILE RESULT: FAILED ({len(errors)} error(s))\n")
        return 1

    print(
        f"CROSS-FILE RESULT: PASSED ({len(seen_canonicals)} unique canonicals, "
        f"{len(groups)} reciprocal translationGroup(s), {expired_count} expired)\n"
    )
    return 0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict_expiry = "--strict-expiry" in sys.argv[1:]
    strict_no_dash = "--strict-no-dash" in sys.argv[1:]
    if not args:
        print("Usage: python validate_journal_post.py [--strict-expiry] [--strict-no-dash] <path-or-glob-to-md-file> [...]")
        sys.exit(1)

    expanded = []
    for arg in args:
        matches = sorted(glob.glob(arg))
        expanded.extend(matches if matches else [arg])

    repo_root = Path(__file__).resolve().parents[4]
    journal_root = repo_root / "frontend" / "content" / "journal"
    valid_slugs = fetch_valid_slugs()
    journal_paths = discover_journal_paths(journal_root)

    exit_code = 0
    if UX_THRESHOLD_CONFLICTS:
        print("=== Rule 41 Cross-Skill Shared Threshold Gate FAILED ===")
        for c in UX_THRESHOLD_CONFLICTS:
            print(f"ERROR: {c}")
        exit_code = 1
    else:
        print(
            f"OK: Rule 41 Single-Source UX Thresholds loaded "
            f"(v{UX_THRESHOLDS.get('version', '?')}, {UX_THRESHOLDS.get('total_features', '?')} features, 0 conflicts)\n"
        )

    metas = []
    for path in expanded:
        code, meta = validate_file(path, valid_slugs, journal_paths, strict_expiry=strict_expiry, strict_no_dash=strict_no_dash)
        if code != 0:
            exit_code = 1
        if meta:
            metas.append(meta)

    if len(metas) > 1:
        cross_code = validate_cross_file_hreflang(metas)
        if cross_code != 0:
            exit_code = 1

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
