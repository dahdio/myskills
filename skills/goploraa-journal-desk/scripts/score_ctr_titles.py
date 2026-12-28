#!/usr/bin/env python3
"""
v3.1 CTR Title Engine & 100-Point Title Scorer for Goploraa Journal Desk.

Implements the Golden Formula:
  Explicit Keyword | Clear Benefit + Curiosity Loop
  (Frontloaded under 55-60 core chars as `seoTitle`, keeping longer descriptive `title` as H1)

100-Point CTR Title Rubric (Publish Threshold >= 75/100):
  1. Explicit Keyword Present & Frontloaded (0-25 pts)
  2. Curiosity Loop: question / trap / vs / number tension (0-25 pts)
  3. Clear Benefit: save money, avoid fine/denial, cost comparison, safety answer (0-20 pts)
  4. Niche Power Word: emotional / authority / urgency / exclusivity (0-15 pts)
  5. Frontloaded & Concise Core Length <= 55-65 chars (0-15 pts)

Batch Guardrail:
  - Generic boring words ("guide", "complete guide", "real costs", "travel budget")
    must appear in <= 20% of seoTitles in any batch.

Usage:
  python score_ctr_titles.py --json candidates.json
  python score_ctr_titles.py --files F:\\BestPlaces\\Goplora\\frontend\\content\\journal\\*.md
"""

import argparse
import glob
import json
from pathlib import Path
import re
import sys

CTR_PUBLISH_THRESHOLD = 75
BORING_WORD_MAX_BATCH_SHARE = 0.20

BORING_WORDS_RE = re.compile(
    r"\b(complete guide|travel guide|real costs|real trip costs|travel budget|guía completa|budget réel|vollständiger guide|reiskosten gids)\b|"
    r"(完全ガイド|완벽 가이드|全攻略)",
    re.I,
)

CURIOSITY_RE = re.compile(
    r"(\?|？|¿|\bvs\.?\b|\bgegn\b|\b対\b|\bمقابل\b|\bמול\b|"
    r"\bmax\b|\bno charging\b|\bno fee\b|\bwithout\b|\bsafe\b|\bopen\b|\bclosed\b|\brule\b|\brules\b|\bregola\b|\bregel\b|\bregels\b|"
    r"\bspar\b|\bsparer\b|\bsave\b|\bsaves\b|\bcheaper\b|\bpricier\b|\bwhy\b|\bhow much\b|\becco\b|\bricorrere\b|\bofficial\b|\boffiziell\b|"
    r"上限|禁令|禁止|禁止令|規制|規定|省|安|お得|절약|방문객|금지|어떻게|얼마|أرخص|وفر|مواعيد|רשמי|זול|מול|halvempi|günstig|combien|quanto|cuál)",
    re.I,
)

DISCOVER_MYSTERY_BAIT_RE = re.compile(
    r"(trap\?|falle\?|함정\?|罠？|陷阱？|\byou won'?t believe\b|\bshocking\b|\bsecret\b|\bmust see\b)",
    re.I,
)

BENEFIT_RE = re.compile(
    r"(\d+|EUR|USD|GBP|CAD|AUD|DKK|NOK|SEK|CHF|HKD|HK\$|JPY|¥|KRW|₩|ILS|₪|AED|SAR|kr\.?|"
    r"\bsave\b|\bcheaper\b|\bavoid\b|\bwithout\b|\bno fine\b|\bfree\b|\boptional\b|"
    r"\bahorra\b|\bmenos\b|\bsans amende\b|\bmoins cher\b|\boh?ne\b|\bsparen\b|\bgünstig|\bsparer\b|\bhalvempi\b|\bzonder\b|\brisparmi|\bcosta meno\b|"
    r"免|省|平|安|お得|절약|무료|أرخص|وفر|זול|spara|sparen|éviter)",
    re.I,
)

POWER_WORDS_RE = re.compile(
    r"(\bban\b|\bmax\b|\bno charging\b|\bverboten\b|\bfine\b|\bfines\b|\bmandatory\b|\boptional\b|\bdenied\b|\bavoid\b|\bsave\b|\bsaves\b|\bcheaper\b|\bpricier\b|\bwarning\b|\bdeadline\b|\bmistake\b|\bdangerous\b|\bdeath road\b|\brule\b|\brules\b|\b24h\b|\b01\.01\.2027\b|\bvs\.?\b|"
    r"\bpflicht\b|\bbußgeld\b|\bgünstigsten\b|\bahorra\b|\bseguro\b|\bobligatoire\b|\boptionnelle\b|\bamende\b|\brefusé\b|\bpericoloso\b|\bboete\b|\bduurder\b|\bsegura\b|\bkrav\b|\bspar\b|\bsparer\b|\bhalvempi\b|\bgegn\b|\bregola\b|\bricorrere\b|"
    r"必須|任意|拒否|上限|禁止|規制|필수|선택|거부|상한|금지|규정|절약|必須填|禁充|新規|避人潮|أرخص|مواعيد|مطار|זול|מול)",
    re.I,
)


def visual_length(s: str) -> int:
    """Estimate SERP display width (CJK characters count as ~1.6 Latin chars)."""
    width = 0.0
    for ch in s:
        o = ord(ch)
        if 0x3000 <= o <= 0x9FFF or 0xAC00 <= o <= 0xD7AF or 0xFF00 <= o <= 0xFFEF:
            width += 1.6
        else:
            width += 1.0
    return round(width)


def score_ctr_title(title: str, keyword: str = "", lang: str = "en") -> dict:
    t = title.strip()
    t_low = t.lower()
    raw_len = len(t)
    vis_len = visual_length(t)

    # 1. Explicit Keyword Present & Frontloaded (0-25)
    kw_pts = 0
    front_half = t_low[: max(24, len(t_low) // 2 + 4)]
    if keyword:
        kw_tokens = [w for w in re.split(r"[\s\-_/|]+", keyword.lower()) if len(w) >= 2]
        hits_front = sum(1 for w in kw_tokens if w in front_half)
        hits_any = sum(1 for w in kw_tokens if w in t_low)
        if kw_tokens and hits_front >= max(1, (len(kw_tokens) + 1) // 2):
            kw_pts = 25
        elif kw_tokens and hits_any >= max(1, (len(kw_tokens) + 1) // 2):
            kw_pts = 20
        elif hits_any >= 1:
            kw_pts = 15
        else:
            kw_pts = 10
    else:
        # Check for clear frontloaded structure (pipe or colon split in first half)
        kw_pts = 25 if ("|" in t[:36] or ":" in t[:36] or "：" in t[:24]) else 18

    # 2. Curiosity Loop (0-25)
    cur_hits = len(CURIOSITY_RE.findall(t))
    has_q = ("?" in t) or ("？" in t) or ("¿" in t)
    if cur_hits >= 2 or (has_q and cur_hits >= 1):
        cur_pts = 25
    elif cur_hits == 1:
        cur_pts = 20
    else:
        cur_pts = 8

    # 3. Clear Benefit (0-20)
    ben_hits = len(BENEFIT_RE.findall(t))
    if ben_hits >= 2:
        ben_pts = 20
    elif ben_hits == 1:
        ben_pts = 16
    else:
        ben_pts = 8

    # 4. Niche Power Word (0-15)
    pw_hits = len(POWER_WORDS_RE.findall(t))
    if pw_hits >= 2:
        pw_pts = 15
    elif pw_hits == 1:
        pw_pts = 12
    else:
        pw_pts = 4

    # 5. Frontloaded & Concise Core Length (0-15)
    # CJK scripts compress concepts into fewer chars, so measure by visual SERP width
    if vis_len <= 56:
        len_pts = 15
    elif vis_len <= 62:
        len_pts = 13
    elif vis_len <= 66:
        len_pts = 10
    else:
        len_pts = 4

    has_boring = bool(BORING_WORDS_RE.search(t))
    has_mystery_bait = bool(DISCOVER_MYSTERY_BAIT_RE.search(t))
    boring_pen = -5 if has_boring else 0
    discover_pen = -10 if has_mystery_bait else 0
    total = max(0, min(100, kw_pts + cur_pts + ben_pts + pw_pts + len_pts + boring_pen + discover_pen))
    passed = total >= CTR_PUBLISH_THRESHOLD and not has_mystery_bait

    return {
        "seoTitle": t,
        "lang": lang,
        "chars": raw_len,
        "serpWidth": vis_len,
        "scores": {
            "keyword": kw_pts,
            "curiosity": cur_pts,
            "benefit": ben_pts,
            "powerWord": pw_pts,
            "length": len_pts,
            "boringPenalty": boring_pen,
        },
        "hasBoringWord": has_boring,
        "total": total,
        "status": "PASS" if passed else "FAIL",
    }


def main():
    parser = argparse.ArgumentParser(description="Score CTR seoTitles using Goploraa v3.1 100-Point Rubric.")
    parser.add_argument("--json", dest="json_file", default="", help="JSON list of {slug, lang, keyword, seoTitle}")
    parser.add_argument("--files", nargs="*", default=[], help="Markdown file globs to inspect seoTitle")
    args = parser.parse_args()

    items = []
    if args.json_file:
        data = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("titles", [])
    elif args.files:
        for pattern in args.files:
            for fp in sorted(glob.glob(pattern)):
                raw = Path(fp).read_text(encoding="utf-8").replace("\r\n", "\n")
                if not raw.startswith("---\n") or "\n---\n" not in raw[4:]:
                    continue
                fm = raw[4 : raw.index("\n---\n", 4)]
                def g(k):
                    m = re.search(rf"^{k}:\s*(.+)$", fm, re.M)
                    if not m:
                        return ""
                    v = m.group(1).strip()
                    if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                        v = v[1:-1]
                    return v.strip()
                seo_t = g("seoTitle") or g("title")
                items.append({"slug": g("slug") or Path(fp).stem, "lang": g("lang") or "en", "keyword": g("trendPhrase"), "seoTitle": seo_t})
    else:
        parser.print_help()
        sys.exit(1)

    results = []
    boring_count = 0
    fail_count = 0
    for it in items:
        res = score_ctr_title(it.get("seoTitle", ""), keyword=it.get("keyword", ""), lang=it.get("lang", "en"))
        res["slug"] = it.get("slug", "")
        results.append(res)
        if res["hasBoringWord"]:
            boring_count += 1
        if res["status"] != "PASS":
            fail_count += 1

    total_n = max(1, len(results))
    boring_pct = boring_count / total_n
    avg_score = round(sum(r["total"] for r in results) / total_n, 1)

    print(f"=== GOPLORAA v3.1 CTR TITLE ENGINE AUDIT ({len(results)} titles | Threshold >= {CTR_PUBLISH_THRESHOLD}/100) ===")
    print(f"Passed: {len(results) - fail_count}/{len(results)} | Avg Score: {avg_score}/100 | Boring-Word Share: {boring_count}/{len(results)} ({boring_pct:.1%}, max 20%)\n")
    for idx, r in enumerate(results, 1):
        sc = r["scores"]
        print(
            f"  #{idx:02d} [{r['status']}] [{r['total']:>3}/100] [{r['lang']:2}] [w={r['serpWidth']:2} c={r['chars']:2}] "
            f"{r['seoTitle']}  (K={sc['keyword']} C={sc['curiosity']} B={sc['benefit']} P={sc['powerWord']} L={sc['length']})"
        )

    if fail_count > 0 or boring_pct > BORING_WORD_MAX_BATCH_SHARE:
        print("\nCTR TITLE AUDIT: FAILED")
        sys.exit(1)
    print("\nCTR TITLE AUDIT: PASSED")
    sys.exit(0)


if __name__ == "__main__":
    main()
