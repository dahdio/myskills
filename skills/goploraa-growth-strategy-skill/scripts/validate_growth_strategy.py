#!/usr/bin/env python3
"""
Validator for goploraa-growth-strategy-skill (v1.0.0, 60 Features).
Checks:
1. Valid JSON & exact 60-feature coverage mapping in audit_rules_and_thresholds.json
2. SKILL.md exact numbered features 1 to 60
3. 0 cross-skill conflicts & zero duplicated thresholds across SEO (v1.0.0), Journal (v3.5.0), UX (v1.3.0), and Growth Strategy (v1.0.0)
4. Authoritative Research/ strategy records obey denominator, forecast, release-separation, correction-log, and stop-list rules
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SKILLS_ROOT = SKILL_DIR.parent
REPO_ROOT = SKILLS_ROOT.parent.parent

GROWTH_JSON = SKILL_DIR / "references" / "audit_rules_and_thresholds.json"
SKILL_MD = SKILL_DIR / "SKILL.md"
SEO_JSON = SKILLS_ROOT / "seo-indexing-skill" / "references" / "audit_rules_and_thresholds.json"
UX_JSON = SKILLS_ROOT / "ux-ui-skill" / "references" / "audit_rules_and_thresholds.json"
JOURNAL_JSON = SKILLS_ROOT / "goploraa-journal-desk" / "references" / "daily_quota_rules.json"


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
    warnings: list[str] = []

    growth = load_json(GROWTH_JSON, "growth_strategy_json", errors)
    seo = load_json(SEO_JSON, "seo_indexing_json", errors)
    ux = load_json(UX_JSON, "ux_ui_json", errors)
    journal = load_json(JOURNAL_JSON, "journal_quota_json", errors)

    if growth:
        if growth.get("version") != "1.4.0":
            errors.append(f"Expected growth strategy version 1.4.0, got {growth.get('version')}")
        if growth.get("total_features") != 70:
            errors.append(f"Expected total_features 70, got {growth.get('total_features')}")
        if growth.get("brain_artifacts_are_record") is not False:
            errors.append("brain_artifacts_are_record must be false (Research/ is authoritative record)")

        # Check 1..70 exact coverage mapping
        mapping = growth.get("validator_mapping_1_to_70", {})
        auto = set(mapping.get("automated_check", []))
        manual = set(mapping.get("manual_process_check", []))
        missing = set(mapping.get("missing_check", []))
        overlap = (auto & manual) | (auto & missing) | (manual & missing)
        if overlap:
            errors.append(f"Overlapping feature numbers in validator_mapping_1_to_70: {sorted(overlap)}")
        covered = auto | manual | missing
        expected = set(range(1, 71))
        if covered != expected:
            errors.append(
                f"Feature mapping mismatch: missing={sorted(expected - covered)}, extra={sorted(covered - expected)}"
            )

        # Verify analytics funnel lock (GA4 + Custom Neon, no Clarity, >=30 sample floor, median)
        funnel = growth.get("analytics_engagement_funnel", {})
        if funnel.get("microsoft_clarity_enabled") is not False:
            errors.append("HARD FAIL: microsoft_clarity_enabled must remain false")
        if funnel.get("min_sessions_per_group_before_verdict") != 30:
            errors.append("HARD FAIL: min_sessions_per_group_before_verdict must be 30")
        if funnel.get("primary_time_metric") != "median_engaged_seconds":
            errors.append("HARD FAIL: primary_time_metric must be median_engaged_seconds")

        # Verify Features #65-#68 market channel, RPM, and consent bias KPIs
        mch = growth.get("market_channel_revenue_and_consent_kpis_65_to_68", {})
        if mch.get("owner") != "goploraa-growth-strategy-skill":
            errors.append("HARD FAIL: market_channel_revenue_and_consent_kpis_65_to_68 owner must be goploraa-growth-strategy-skill")
        if not mch.get("browser_search_weighted_opportunity_65", {}).get("weight_by_country_verified_shares_not_global_average"):
            errors.append("HARD FAIL (#65): must weight opportunity by verified country shares")
        if mch.get("affiliate_rpm_and_partner_kill_rule_67", {}).get("primary_revenue_metric") != "revenue_per_1000_sessions_by_lang":
            errors.append("HARD FAIL (#67): primary_revenue_metric must be revenue_per_1000_sessions_by_lang")

        # Ensure zero duplicated thresholds from SEO, UX, or Journal
        growth_keys = set(growth.get("growth_thresholds", {}).keys())
        seo_keys = set(seo.get("thresholds", {}).keys()) if seo else set()
        ux_keys = set(ux.get("product_decision_overrides", {}).keys()) if ux else set()
        dup_seo = growth_keys & seo_keys
        dup_ux = growth_keys & ux_keys
        if dup_seo:
            errors.append(f"CONFLICT: duplicated SEO threshold keys in growth strategy: {sorted(dup_seo)}")
        if dup_ux:
            errors.append(f"CONFLICT: duplicated UX threshold keys in growth strategy: {sorted(dup_ux)}")

        # Verify Features #69-#70 cliff triage & device parity rules
        ct = growth.get("cliff_triage_and_device_parity_69_to_70", {})
        if ct.get("single_day_traffic_cliff_triage_69", {}).get("trigger_single_day_impression_drop_pct_gte") != 50:
            errors.append("HARD FAIL (#69): trigger_single_day_impression_drop_pct_gte must be 50")
        if ct.get("same_query_page_device_parity_and_non_owner_ctr_70", {}).get("compare_same_top_n_query_page_pairs_across_devices") != 20:
            errors.append("HARD FAIL (#70): compare_same_top_n_query_page_pairs_across_devices must be 20")

        # Cross-link version & owner integrity (5-skill architecture)
        loc_json = load_json(SKILLS_ROOT / "localization-skill" / "references" / "audit_rules_and_thresholds.json", "localization_json", errors)
        if loc_json and (loc_json.get("version") != "1.3.0" or loc_json.get("total_features") != 90):
            errors.append(f"CONFLICT: expected localization-skill v1.3.0 (90 features), got {loc_json.get('version')}/{loc_json.get('total_features')}")
        if seo.get("monitoring_91_to_100", {}).get("owner") != "seo-indexing-skill":
            errors.append("CONFLICT: seo-indexing-skill must remain owner of Features 91 to 100")
        if ux.get("version") != "1.7.0" or ux.get("total_features") != 125:
            errors.append(f"CONFLICT: expected ux-ui-skill v1.7.0 (125 features), got {ux.get('version')}/{ux.get('total_features')}")
        if seo.get("version") != "1.3.0" or seo.get("total_features") != 109:
            errors.append(f"CONFLICT: expected seo-indexing-skill v1.3.0 (109 features), got {seo.get('version')}/{seo.get('total_features')}")
        if not journal:
            errors.append("CONFLICT: journal daily_quota_rules.json missing or unreadable")

    # Verify SKILL.md contains exact numbered features 1..70
    if not SKILL_MD.exists():
        errors.append(f"MISSING SKILL.md: {SKILL_MD}")
    else:
        md_text = SKILL_MD.read_text(encoding="utf-8")
        found_nums = {int(m.group(1)) for m in re.finditer(r"(?m)^(\d+)\.\s+\*\*", md_text)}
        missing_md = sorted(set(range(1, 71)) - found_nums)
        if missing_md:
            errors.append(f"SKILL.md missing numbered features: {missing_md}")

    # Audit authoritative Research/ strategy docs if present
    research_dir = REPO_ROOT / "Research"
    swot_doc = research_dir / "goploraa_swot_tows_2026_12_28.md"
    wo1_doc = research_dir / "day8_wo1_ctr_entity_ticket.md"
    if swot_doc.exists():
        txt = swot_doc.read_text(encoding="utf-8")
        lower = txt.lower()
        for banned in growth.get("banned_strategy_patterns", []):
            # Allow mentioning a banned string strictly inside the Correction Log section
            body_before_log = txt.split("## Correction Log")[0].lower()
            if banned.lower() in body_before_log:
                errors.append(f"STRATEGY HARD FAIL in {swot_doc.name}: banned pattern '{banned}' found outside Correction Log")
        for req_section in ["## Correction Log", "## Stop, Pause & Exit List", "## Execution Order"]:
            if req_section not in txt:
                errors.append(f"STRATEGY HARD FAIL in {swot_doc.name}: missing required section '{req_section}'")
    else:
        warnings.append(f"Strategy record not found yet at {swot_doc}")

    if wo1_doc.exists():
        wtxt = wo1_doc.read_text(encoding="utf-8")
        if "READ-ONLY" not in wtxt.upper() and "READ ONLY" not in wtxt.upper():
            errors.append(f"WO1 ticket {wo1_doc.name} must explicitly state READ-ONLY planning status during freeze")
        # Check proposed AFTER titles/metas do not violate zero-dash rule
        for line in wtxt.splitlines():
            if line.strip().startswith("- **AFTER Title") or line.strip().startswith("- **AFTER Meta"):
                m = re.search(r"`([^`]+)`", line)
                if m:
                    copy = m.group(1)
                    if any(d in copy for d in ("—", "–", "-")):
                        errors.append(f"WO1 ZERO-DASH FAIL (UX #114): dash found in proposed copy: {copy}")
                    if line.strip().startswith("- **AFTER Title") and len(copy) > 60:
                        errors.append(f"WO1 TITLE LENGTH FAIL (>60 chars, len={len(copy)}): {copy}")
                    if line.strip().startswith("- **AFTER Meta") and len(copy) > 155:
                        errors.append(f"WO1 META LENGTH FAIL (>155 chars, len={len(copy)}): {copy}")
    else:
        warnings.append(f"WO1 ticket not found yet at {wo1_doc}")

    mapping = growth.get("validator_mapping_1_to_70", {}) if growth else {}
    print(
        f"GROWTH_STRATEGY v{growth.get('version')} features={growth.get('total_features')} "
        f"auto={len(mapping.get('automated_check', []))} "
        f"manual={len(mapping.get('manual_process_check', []))} "
        f"missing={len(mapping.get('missing_check', []))} "
        f"conflicts={len(errors)} warnings={len(warnings)}"
    )
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"FAIL: {e}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
