#!/usr/bin/env python3
"""
Validator for localization-skill (v1.0.0, 80 Features) + 5-skill conflict check.
Checks:
1. Valid JSON & exact 80-feature coverage mapping in localization-skill/references/audit_rules_and_thresholds.json
2. SKILL.md contains exact numbered features 1 to 80
3. languages_registry.json integrity:
   - Exact 17 languages (en Base + wave_order 1..16 matching locked sequence)
   - Separate tier (readiness) vs wave_order (market sequence)
   - HARD FAIL if any language sets translation_ready=true with published_localized_rows == 0 or pending reviewer
   - HARD FAIL if any non-Base language has tier_stage == 'live' while variant_locked == false
   - Verifies signal_watch=true on sv and variant_locked=false pending proof on es/pt/ar
4. Zero cross-skill threshold or version conflicts across all 5 skills:
   localization-skill (v1.0.0, 80), goploraa-growth-strategy-skill (v1.1.0, 62),
   seo-indexing-skill (v1.1.0, 103), ux-ui-skill (v1.4.0, 118), goploraa-journal-desk (v3.5.0)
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

    # 1. Localization skill version & 80-feature mapping
    if loc:
        if loc.get("version") != "1.0.0":
            errors.append(f"localization-skill version expected 1.0.0, got {loc.get('version')}")
        if loc.get("total_features") != 80:
            errors.append(f"localization-skill total_features expected 80, got {loc.get('total_features')}")

        mapping = loc.get("validator_mapping_1_to_80", {})
        auto = set(mapping.get("automated_check", []))
        manual = set(mapping.get("manual_process_check", []))
        missing = set(mapping.get("missing_check", []))
        overlap = (auto & manual) | (auto & missing) | (manual & missing)
        if overlap:
            errors.append(f"Overlapping feature numbers in validator_mapping_1_to_80: {sorted(overlap)}")
        covered = auto | manual | missing
        expected = set(range(1, 81))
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

    # 2. Verify SKILL.md has exact numbered features 1..80
    if not SKILL_MD.exists():
        errors.append(f"MISSING SKILL.md: {SKILL_MD}")
    else:
        md_text = SKILL_MD.read_text(encoding="utf-8")
        found_nums = {int(m.group(1)) for m in re.finditer(r"(?m)^(\d+)\.\s+\*\*", md_text)}
        missing_md = sorted(set(range(1, 81)) - found_nums)
        if missing_md:
            errors.append(f"SKILL.md missing numbered features: {missing_md}")

    # 3. Verify 17-language registry & locked wave order & readiness truth
    langs = reg.get("languages", []) if reg else []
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

        if not by_code.get("sv", {}).get("signal_watch", False):
            errors.append("Expected sv signal_watch=true")
        for pending_var in ("es", "pt", "ar"):
            if by_code.get(pending_var, {}).get("variant_locked", True) is not False:
                errors.append(f"Expected {pending_var} variant_locked=false until market/variant proof locked")

    # 4. Five-skill version & zero-conflict verification
    if growth and (growth.get("version") != "1.1.0" or growth.get("total_features") != 62):
        errors.append(f"CONFLICT: expected growth v1.1.0/62, got {growth.get('version')}/{growth.get('total_features')}")
    if seo and (seo.get("version") != "1.1.0" or seo.get("total_features") != 103):
        errors.append(f"CONFLICT: expected seo v1.1.0/103, got {seo.get('version')}/{seo.get('total_features')}")
    if ux and (ux.get("version") != "1.4.0" or ux.get("total_features") != 118):
        errors.append(f"CONFLICT: expected ux v1.4.0/118, got {ux.get('version')}/{ux.get('total_features')}")
    if not journal:
        errors.append("CONFLICT: journal daily_quota_rules.json missing")

    # Ensure zero duplicated keys between localization & other skills
    loc_keys = set(loc.get("hybrid_detection_rules", {}).keys()) | set(loc.get("script_serp_caps", {}).keys())
    seo_keys = set(seo.get("thresholds", {}).keys()) if seo else set()
    ux_keys = set(ux.get("product_decision_overrides", {}).keys()) if ux else set()
    growth_keys = set(growth.get("growth_thresholds", {}).keys()) if growth else set()
    for label, other in (("seo", seo_keys), ("ux", ux_keys), ("growth", growth_keys)):
        dup = loc_keys & other
        if dup:
            errors.append(f"CONFLICT: duplicated keys between localization and {label}: {sorted(dup)}")

    mapping = loc.get("validator_mapping_1_to_80", {}) if loc else {}
    print(
        f"LOCALIZATION v{loc.get('version')} features={loc.get('total_features')} "
        f"langs={len(langs)} "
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
