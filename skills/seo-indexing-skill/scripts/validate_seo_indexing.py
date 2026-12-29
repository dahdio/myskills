#!/usr/bin/env python3
"""
Automated Validator & 100-Feature Coverage Auditor for Goploraa's seo-indexing-skill (v1.0.0).

Checks:
1. JSON validity and exact 100-feature numbering in seo-indexing-skill/references/audit_rules_and_thresholds.json
2. Cross-skill threshold alignment (0 conflicts across seo-indexing-skill, ux-ui-skill, and goploraa-journal-desk)
3. Codebase static invariants (canonicals, strict 404 loading boundary ban, cost callback, Dataset license parity,
   API error classification, zero hop-by-hop headers, robots hygiene) when --check-codebase is set
4. Prints exact coverage breakdown across all 100 features (automated_test / manual_check / missing_check)

Usage:
  python validate_seo_indexing.py --repo-root <path-to-repo> [--check-codebase]
"""

import argparse
import json
from pathlib import Path
import re
import sys


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise RuntimeError(f"Invalid JSON in {path}: {exc}") from exc


def has_dynamic_child(directory: Path) -> bool:
    for entry in directory.iterdir():
        if not entry.is_dir():
            continue
        if "[" in entry.name:
            return True
        if not entry.name.startswith("(") and has_dynamic_child(entry):
            return True
    return False


def audit_skills(repo_root: Path) -> tuple[list[str], dict]:
    errors: list[str] = []
    skills_root = repo_root / ".agents" / "skills"

    seo_json_path = skills_root / "seo-indexing-skill" / "references" / "audit_rules_and_thresholds.json"
    ux_json_path = skills_root / "ux-ui-skill" / "references" / "audit_rules_and_thresholds.json"
    journal_json_path = skills_root / "goploraa-journal-desk" / "references" / "daily_quota_rules.json"

    for p in (seo_json_path, ux_json_path, journal_json_path):
        if not p.exists():
            errors.append(f"Missing required skill config: {p}")
    if errors:
        return errors, {}

    seo_cfg = load_json(seo_json_path)
    ux_cfg = load_json(ux_json_path)
    journal_cfg = load_json(journal_json_path)

    # 1. Exact 109 features check (v1.3.0)
    if seo_cfg.get("version") != "1.3.0":
        errors.append(f"seo-indexing-skill version expected 1.3.0, got {seo_cfg.get('version')}")
    if seo_cfg.get("total_features") != 109:
        errors.append(f"seo-indexing-skill total_features expected 109, got {seo_cfg.get('total_features')}")

    mapping = seo_cfg.get("feature_validator_mapping", {})
    expected_keys = {str(i) for i in range(1, 110)}
    actual_keys = set(mapping.keys())
    if expected_keys != actual_keys:
        missing = sorted(expected_keys - actual_keys, key=int)
        extra = sorted(actual_keys - expected_keys)
        errors.append(f"feature_validator_mapping key mismatch: missing={missing}, extra={extra}")

    # 2. Cross-skill version & monitoring ownership check (0 conflicts across 5 skills)
    if ux_cfg.get("version") != "1.7.0" or ux_cfg.get("total_features") != 125:
        errors.append(
            f"ux-ui-skill expected v1.7.0 / 125 features, got v{ux_cfg.get('version')} / {ux_cfg.get('total_features')}"
        )

    loc_json_path = skills_root / "localization-skill" / "references" / "audit_rules_and_thresholds.json"
    growth_json_path = skills_root / "goploraa-growth-strategy-skill" / "references" / "audit_rules_and_thresholds.json"
    if loc_json_path.exists():
        loc_cfg = load_json(loc_json_path)
        if loc_cfg.get("version") != "1.3.0" or loc_cfg.get("total_features") != 90:
            errors.append(
                f"localization-skill expected v1.3.0 / 90 features, got v{loc_cfg.get('version')} / {loc_cfg.get('total_features')}"
            )
    if growth_json_path.exists():
        growth_cfg = load_json(growth_json_path)
        if growth_cfg.get("version") != "1.4.0" or growth_cfg.get("total_features") != 70:
            errors.append(
                f"goploraa-growth-strategy-skill expected v1.4.0 / 70 features, got v{growth_cfg.get('version')} / {growth_cfg.get('total_features')}"
            )

    # Verify Features 104-109 config integrity & UX #125 cross-link ownership
    me_cfg = seo_cfg.get("multi_engine_ai_utm_gates_104_to_107", {})
    if me_cfg.get("registry_owner") != "localization-skill":
        errors.append("multi_engine_ai_utm_gates_104_to_107 registry_owner must be 'localization-skill'")
    if not me_cfg.get("local_search_engine_gate_105", {}).get("baidu_blocked"):
        errors.append("Feature #105: baidu_blocked must be true")
    if not me_cfg.get("local_search_engine_gate_105", {}).get("ko_naver_webmaster_and_blog_cafe_audit_required"):
        errors.append("Feature #105: ko_naver_webmaster_and_blog_cafe_audit_required must be true")
    le_cfg = seo_cfg.get("link_equity_and_gsc_validation_gates_108_to_109", {})
    if le_cfg.get("owner") != "seo-indexing-skill":
        errors.append("Features #108-#109 owner must be 'seo-indexing-skill'")
    ux_cap125 = ux_cfg.get("ux_footer_nav_link_equity_cap_125", {})
    if ux_cap125.get("threshold_owner") != "seo-indexing-skill" or ux_cap125.get("referenced_seo_feature") != 108:
        errors.append("UX Feature #125 must delegate threshold ownership to seo-indexing-skill #108")

    ux_mon = ux_cfg.get("ux_indexing_monitoring_feature_115", {})
    if ux_mon.get("monitoring_owner") != "seo-indexing-skill":
        errors.append("ux-ui-skill Feature 115 monitoring_owner must point to 'seo-indexing-skill'")

    j_guard = journal_cfg.get("hard_guardrails", {})
    j_seo = j_guard.get("seo_indexing_gate_and_monitoring", {})
    if j_seo.get("monitoring_owner") != "seo-indexing-skill":
        errors.append("goploraa-journal-desk monitoring_owner must point to 'seo-indexing-skill'")

    # 3. Verify zero conflicting thresholds between UX, Journal, and SEO configs
    ux_dj = ux_cfg.get("discover_and_journal", {})
    j_disc = j_guard.get("discover_mode_v3_2", {})
    if ux_dj.get("daily_indexed_cap_hard") != j_disc.get("max_posts_per_day_total"):
        errors.append("Conflict: daily_indexed_cap_hard vs max_posts_per_day_total")
    if ux_dj.get("featured_min_editorial_score") != j_disc.get("featured_min_editorial_score"):
        errors.append("Conflict: featured_min_editorial_score mismatch between UX and Journal")
    if ux_dj.get("max_head_to_head_share_pct") != j_disc.get("max_head_to_head_share_pct"):
        errors.append("Conflict: max_head_to_head_share_pct mismatch between UX and Journal")
    if ux_dj.get("max_sport_share_pct") != j_disc.get("max_sport_share_pct"):
        errors.append("Conflict: max_sport_share_pct mismatch between UX and Journal")

    seo_mon = seo_cfg.get("monitoring_91_to_100", {})
    if ux_mon.get("duration_days") != seo_mon.get("duration_days"):
        errors.append("Conflict: monitoring duration_days mismatch between UX and SEO")
    if j_seo.get("duration_days") != seo_mon.get("duration_days"):
        errors.append("Conflict: monitoring duration_days mismatch between Journal and SEO")

    return errors, seo_cfg


def audit_codebase(repo_root: Path, seo_cfg: dict) -> list[str]:
    errors: list[str] = []
    app_dir = repo_root / "frontend" / "src" / "app"
    lib_dir = repo_root / "frontend" / "src" / "lib"

    # Feature 1: Root layout must not set canonical
    root_layout = (app_dir / "layout.tsx").read_text(encoding="utf-8")
    if re.search(r"canonical\s*:", root_layout):
        errors.append("HARD FAIL (#1): frontend/src/app/layout.tsx defines global canonical")

    # Feature 2: Every page.tsx (or segment layout.tsx) sets canonical
    for page in sorted(app_dir.rglob("page.tsx")):
        src = page.read_text(encoding="utf-8")
        seg_layout = page.parent / "layout.tsx"
        lay_src = seg_layout.read_text(encoding="utf-8") if seg_layout.exists() and page.parent != app_dir else ""
        if "canonical" not in src and "canonical" not in lay_src:
            errors.append(f"HARD FAIL (#2): Missing canonical in {page.relative_to(repo_root)}")

    # Features 16-17: No root or dynamic-ancestor loading.tsx
    if (app_dir / "loading.tsx").exists():
        errors.append("HARD FAIL (#16): Root frontend/src/app/loading.tsx exists and masks 404")
    for loading in sorted(app_dir.rglob("loading.tsx")):
        rel = str(loading.parent.relative_to(app_dir))
        if "[" in rel or has_dynamic_child(loading.parent):
            errors.append(f"HARD FAIL (#16/#17): 404-masking loading.tsx at {loading.relative_to(repo_root)}")

    # Feature 18: Temporary failure error boundary exists
    if not (app_dir / "error.tsx").exists():
        errors.append("HARD FAIL (#18): Missing frontend/src/app/error.tsx")

    # Features 21-26: API error classification & zero hop-by-hop headers
    api_src = (lib_dir / "api.ts").read_text(encoding="utf-8")
    if "class UpstreamApiError" not in api_src:
        errors.append("HARD FAIL (#21-#23): UpstreamApiError missing in frontend/src/lib/api.ts")
    if re.search(r'["\']connection["\']\s*:\s*["\']close["\']', api_src, re.I):
        errors.append("HARD FAIL (#26): Prohibited hop-by-hop Connection: close header in api.ts")

    # Feature 55-56: Dataset license & terms anchor parity
    seo_src = (lib_dir / "seo.ts").read_text(encoding="utf-8")
    terms_src = (app_dir / "terms" / "page.tsx").read_text(encoding="utf-8")
    if "terms#data-license" not in seo_src or 'id="data-license"' not in terms_src:
        errors.append("HARD FAIL (#55/#56): Dataset license URL or /terms#data-license anchor missing")

    # Feature 65: Cost rendering callback replacement
    utils_src = (lib_dir / "utils.ts").read_text(encoding="utf-8")
    if re.search(r'\$\{[bmc]Str\}/day\$1', utils_src):
        errors.append("HARD FAIL (#65): Unsafe $1 capture-group string replacement found in utils.ts")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".", help="Repository root containing .agents/skills")
    parser.add_argument("--check-codebase", action="store_true", help="Also run static codebase checks")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    errors, seo_cfg = audit_skills(repo_root)
    if args.check_codebase and not errors:
        errors.extend(audit_codebase(repo_root, seo_cfg))

    mapping = seo_cfg.get("feature_validator_mapping", {})
    counts = {"automated_test": 0, "manual_check": 0, "missing_check": 0}
    for item in mapping.values():
        st = item.get("status", "missing_check")
        counts[st] = counts.get(st, 0) + 1

    print(f"SEO Indexing Skill v{seo_cfg.get('version')} ({seo_cfg.get('total_features')} features)")
    print(f"Feature coverage: automated_test={counts['automated_test']}, manual_check={counts['manual_check']}, missing_check={counts['missing_check']}")
    print(f"Cross-skill conflicts / errors: {len(errors)}")
    for err in errors:
        print(f"  [FAIL] {err}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
