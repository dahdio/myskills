#!/usr/bin/env python3
"""
Validator for localization-skill (v1.2.0, 89 Features) + 5-skill conflict check.
Checks:
1. Valid JSON & exact 89-feature coverage mapping in localization-skill/references/audit_rules_and_thresholds.json
2. SKILL.md contains exact numbered features 1 to 89
3. languages_registry.json integrity & Feature #89 Market Profile Completeness Gate:
   - Exact 17 languages (en Base + wave_order 1..16 matching locked sequence)
   - Separate tier (readiness) vs wave_order (market sequence)
   - HARD FAIL if any language sets translation_ready=true with published_localized_rows == 0 or pending reviewer
   - HARD FAIL if any non-Base language has tier_stage == 'live' while variant_locked == false
   - Verifies signal_watch=true on sv and variant_locked=false pending proof on es/pt/ar
   - HARD FAIL if ANY language is missing any of the 7 market ecosystem profiles or required fields:
     browser_profile, search_profile, ai_search_profile, social_profile, affiliate_profile,
     payment_trust_profile, legal_privacy_profile
   - HARD FAIL if browser shares lack verified StatCounter source URL(s), period, or verified date
   - HARD FAIL on missing wave-specific launch gates:
     * all waves: browser_test_gate + Bing/IndexNow gate
     * ko: Naver gate
     * ja: Japan stealth marketing PR disclosure rule
     * de / fr: Firefox desktop + strict cookie consent proof
     * he / ar: Safari RTL proof
     * zh: Baidu explicitly blocked (zh-Hant HK/TW only)
4. Zero cross-skill threshold or version conflicts across all 5 skills:
   localization-skill (v1.2.0, 89), goploraa-growth-strategy-skill (v1.3.0, 68),
   seo-indexing-skill (v1.2.0, 107), ux-ui-skill (v1.6.0, 124), goploraa-journal-desk (v3.7.0, Rule 43)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SKILLS_ROOT = SKILL_DIR.parent

LOC_JSON = SKILL_DIR / "references" / "audit_rules_and_thresholds.json"
REG_JSON = SKILL_DIR / "references" / "languages_registry.json"
SKILL_MD = SKILL_DIR / "SKILL.md"
GROWTH_JSON = SKILLS_ROOT / "goploraa-growth-strategy-skill" / "references" / "audit_rules_and_thresholds.json"
SEO_JSON = SKILLS_ROOT / "seo-indexing-skill" / "references" / "audit_rules_and_thresholds.json"
UX_JSON = SKILLS_ROOT / "ux-ui-skill" / "references" / "audit_rules_and_thresholds.json"
JOURNAL_JSON = SKILLS_ROOT / "goploraa-journal-desk" / "references" / "daily_quota_rules.json"

LOCKED_WAVE_ORDER = [
    "en", "it", "he", "es", "ja", "de", "fr",
    "sv", "nl", "ko", "zh", "pt", "ar",
    "da", "fi", "no", "is",
]


def load_json(path: Path, label: str, errors: list[str]) -> dict:
    if not path.exists():
        errors.append(f"MISSING {label}: {path}")
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"INVALID JSON in {label}: {exc}")
        return {}


def main() -> int:
    errors: list[str] = []

    loc = load_json(LOC_JSON, "localization_json", errors)
    reg = load_json(REG_JSON, "languages_registry_json", errors)
    growth = load_json(GROWTH_JSON, "growth_strategy_json", errors)
    seo = load_json(SEO_JSON, "seo_indexing_json", errors)
    ux = load_json(UX_JSON, "ux_ui_json", errors)
    journal = load_json(JOURNAL_JSON, "journal_quota_json", errors)

    # 1. Localization skill version & 90-feature mapping
    if loc:
        if loc.get("version") != "1.3.0":
            errors.append(f"localization-skill version expected 1.3.0, got {loc.get('version')}")
        if loc.get("total_features") != 90:
            errors.append(f"localization-skill total_features expected 90, got {loc.get('total_features')}")

        mapping = loc.get("validator_mapping_1_to_90", {})
        auto = set(mapping.get("automated_check", []))
        manual = set(mapping.get("manual_process_check", []))
        missing = set(mapping.get("missing_check", []))
        overlap = (auto & manual) | (auto & missing) | (manual & missing)
        if overlap:
            errors.append(f"Overlapping feature numbers in validator_mapping_1_to_90: {sorted(overlap)}")
        covered = auto | manual | missing
        expected = set(range(1, 91))
        if covered != expected:
            errors.append(
                f"Feature mapping mismatch: missing={sorted(expected - covered)}, extra={sorted(covered - expected)}"
            )

        # Verify hybrid hardening rules locked
        hd = loc.get("hybrid_detection_rules", {})
        if hd.get("dismiss_persistence") != "sessionStorage_only_never_permanent_cookie":
            errors.append("HARD FAIL: dismiss_persistence must be sessionStorage_only_never_permanent_cookie")
        if hd.get("geo_log_ip") is not False:
            errors.append("HARD FAIL: geo_log_ip must be false")
        if hd.get("abort_auto_switch_timeout_ms") != 400:
            errors.append("HARD FAIL: abort_auto_switch_timeout_ms must be 400")

        # Verify Feature #81 cross-link ownership
        eng81 = loc.get("language_engagement_comparison_feature_81", {})
        if eng81.get("funnel_thresholds_owner") != "goploraa-growth-strategy-skill":
            errors.append("HARD FAIL: Feature #81 funnel_thresholds_owner must be goploraa-growth-strategy-skill")

        # Verify Features #82-#89 market ecosystem schema
        mep = loc.get("market_ecosystem_profiles_82_to_89", {})
        if mep.get("data_owner") != "localization-skill":
            errors.append("HARD FAIL: market_ecosystem_profiles_82_to_89 data_owner must be localization-skill")

        # Verify Feature #90 Cross-Language Query-on-English Priority Queue
        q90 = loc.get("cross_language_query_on_english_queue_feature_90", {})
        if q90.get("owner") != "localization-skill" or q90.get("max_position") != 15:
            errors.append("HARD FAIL (#90): cross_language_query_on_english_queue_feature_90 missing or misconfigured")

    # 2. Verify SKILL.md has exact numbered features 1..90
    if not SKILL_MD.exists():
        errors.append(f"MISSING SKILL.md: {SKILL_MD}")
    else:
        md_text = SKILL_MD.read_text(encoding="utf-8")
        found_nums = {int(m.group(1)) for m in re.finditer(r"(?m)^(\d+)\.\s+\*\*", md_text)}
        missing_md = sorted(set(range(1, 91)) - found_nums)
        if missing_md:
            errors.append(f"SKILL.md missing numbered features: {missing_md}")

    # 3. Verify 17-language registry, locked wave order, readiness truth & Feature #89 completeness
    langs = reg.get("languages", []) if reg else []
    req_blocks = loc.get("market_ecosystem_profiles_82_to_89", {}).get("required_fields_per_block", {}) if loc else {}
    profiles_complete = 0
    if len(langs) != 17:
        errors.append(f"Expected 17 languages in registry, got {len(langs)}")
    else:
        ordered = [item["code"] for item in sorted(langs, key=lambda x: x.get("wave_order", 999))]
        if ordered != LOCKED_WAVE_ORDER:
            errors.append(f"Locked wave order mismatch: expected {LOCKED_WAVE_ORDER}, got {ordered}")

        by_code = {item["code"]: item for item in langs}
        for code, item in by_code.items():
            pub = item.get("published_localized_rows", 0)
            rev = item.get("native_reviewer", "")
            ready = item.get("translation_ready", False)
            if code != "en" and ready and (pub <= 0 or "pending" in str(rev).lower() or not rev):
                errors.append(
                    f"HARD FAIL: {code} marked translation_ready=true without published rows ({pub}) and reviewer ({rev})"
                )
            if item.get("tier_stage") == "live" and not item.get("variant_locked", False):
                errors.append(f"HARD FAIL: {code} live without variant_locked=true")

            # Feature #89: Verify all 7 market ecosystem profile blocks & required fields
            lang_ok = True
            for block_name, fields in req_blocks.items():
                block = item.get(block_name)
                if not isinstance(block, dict):
                    errors.append(f"HARD FAIL (#89): {code} missing profile block '{block_name}'")
                    lang_ok = False
                    continue
                for fld in fields:
                    if fld not in block:
                        errors.append(f"HARD FAIL (#89): {code}.{block_name} missing field '{fld}'")
                        lang_ok = False
                    elif block[fld] in ("", []) and fld != "webmaster_verified_local":
                        errors.append(f"HARD FAIL (#89): {code}.{block_name}.{fld} is empty")
                        lang_ok = False

            # Verify StatCounter source & date & non-empty verified shares
            bp = item.get("browser_profile", {})
            sources = bp.get("browser_share_source", [])
            if not sources or not all("gs.statcounter.com" in s for s in sources):
                errors.append(f"HARD FAIL (#82/#89): {code} missing verified gs.statcounter.com browser_share_source")
                lang_ok = False
            if not re.match(r"^202\d-\d{2}-\d{2}$", str(bp.get("browser_share_verified_date", ""))):
                errors.append(f"HARD FAIL (#82/#89): {code} missing ISO browser_share_verified_date")
                lang_ok = False
            shares = bp.get("browser_shares_verified", {})
            if not shares or any(not v.get("all_devices_pct") or not v.get("desktop_pct") for v in shares.values()):
                errors.append(f"HARD FAIL (#82/#89): {code} missing verified all_devices_pct or desktop_pct shares")
                lang_ok = False

            # Wave launch hard gates (#89)
            sp = item.get("search_profile", {})
            lp = item.get("legal_privacy_profile", {})
            if not bp.get("browser_test_gate"):
                errors.append(f"HARD FAIL (#89): {code} missing browser_test_gate")
                lang_ok = False
            if not sp.get("indexnow_required") or "bing" not in str(sp.get("search_index_gate", "")).lower():
                errors.append(f"HARD FAIL (#89): {code} missing Bing/IndexNow search_index_gate")
                lang_ok = False
            if code == "ko" and "naver" not in str(sp.get("search_index_gate", "")).lower():
                errors.append("HARD FAIL (#89): ko missing mandatory Naver gate")
                lang_ok = False
            if code == "ja" and ("pr" not in str(lp.get("special_disclosure_rule", "")).lower() or "stealth" not in str(lp.get("special_disclosure_rule", "")).lower()):
                errors.append("HARD FAIL (#89): ja missing mandatory Japan stealth-marketing PR disclosure rule")
                lang_ok = False
            if code in ("de", "fr"):
                if "firefox" not in str(bp.get("browser_test_gate", "")).lower():
                    errors.append(f"HARD FAIL (#89): {code} missing Firefox desktop test gate")
                    lang_ok = False
                if "strict_opt_in" not in str(lp.get("cookie_consent_mode", "")).lower():
                    errors.append(f"HARD FAIL (#89): {code} missing strict opt-in cookie consent mode")
                    lang_ok = False
            if code in ("he", "ar"):
                gate_txt = str(bp.get("browser_test_gate", "")).lower()
                if "safari" not in gate_txt or "rtl" not in gate_txt:
                    errors.append(f"HARD FAIL (#89): {code} missing Safari RTL test gate")
                    lang_ok = False
            if code == "zh" and "baidu" not in str(sp.get("search_local_engine", "")).lower():
                errors.append("HARD FAIL (#89): zh missing explicit Baidu-blocked rule")
                lang_ok = False

            if lang_ok:
                profiles_complete += 1

        if not by_code.get("sv", {}).get("signal_watch", False):
            errors.append("Expected sv signal_watch=true")
        for pending_var in ("es", "pt", "ar"):
            if by_code.get(pending_var, {}).get("variant_locked", True) is not False:
                errors.append(f"Expected {pending_var} variant_locked=false until market/variant proof locked")

    # 4. Five-skill version & zero-conflict verification
    if growth and (growth.get("version") != "1.4.0" or growth.get("total_features") != 70):
        errors.append(f"CONFLICT: expected growth v1.4.0/70, got {growth.get('version')}/{growth.get('total_features')}")
    if seo and (seo.get("version") != "1.3.0" or seo.get("total_features") != 109):
        errors.append(f"CONFLICT: expected seo v1.3.0/109, got {seo.get('version')}/{seo.get('total_features')}")
    if ux and (ux.get("version") != "1.7.0" or ux.get("total_features") != 125):
        errors.append(f"CONFLICT: expected ux v1.7.0/125, got {ux.get('version')}/{ux.get('total_features')}")
    if not journal:
        errors.append("CONFLICT: journal daily_quota_rules.json missing")
    else:
        r43 = journal.get("hard_guardrails", {}).get("market_profile_briefing_check_rule_43", {})
        if r43.get("version") != "3.7.0" or r43.get("profile_data_owner") != "localization-skill":
            errors.append("CONFLICT: journal Rule 43 missing or wrong owner/version (expected v3.7.0 / localization-skill)")
        r44 = journal.get("hard_guardrails", {}).get("ai_overview_single_fact_zero_click_filter_rule_44", {})
        if r44.get("version") != "3.8.0" or r44.get("owner") != "goploraa-journal-desk":
            errors.append("CONFLICT: journal Rule 44 missing or wrong owner/version (expected v3.8.0 / goploraa-journal-desk)")

    # Ensure zero duplicated threshold keys between localization & other skills
    loc_keys = set(loc.get("hybrid_detection_rules", {}).keys()) | set(loc.get("script_serp_caps", {}).keys())
    seo_keys = set(seo.get("thresholds", {}).keys()) if seo else set()
    ux_keys = set(ux.get("product_decision_overrides", {}).keys()) if ux else set()
    growth_keys = set(growth.get("growth_thresholds", {}).keys()) if growth else set()
    for label, other in (("seo", seo_keys), ("ux", ux_keys), ("growth", growth_keys)):
        dup = loc_keys & other
        if dup:
            errors.append(f"CONFLICT: duplicated keys between localization and {label}: {sorted(dup)}")

    mapping = loc.get("validator_mapping_1_to_90", {}) if loc else {}
    print(
        f"LOCALIZATION v{loc.get('version')} features={loc.get('total_features')} "
        f"langs={len(langs)} profiles_complete={profiles_complete}/17 "
        f"auto={len(mapping.get('automated_check', []))} "
        f"manual={len(mapping.get('manual_process_check', []))} "
        f"missing={len(mapping.get('missing_check', []))} "
        f"conflicts={len(errors)}"
    )
    for err in errors:
        print(f"FAIL: {err}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
