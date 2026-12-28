#!/usr/bin/env python3
"""
Merged Rule 16 + Rule 17 Unified Pre-Publish Gate for The Goploraa Journal.
Runs ONE command and produces ONE PASS/FAIL report for human approval:
  1. Localization & Country Tier JSON integrity (152 countries aligned)
  2. Full 23-rule Python audit across ALL EN + localized Journal Markdown files
     (em-dashes, multilingual cliches with line numbers, live API slugs, broken internal links,
      Sensitive Tone, YMYL, reviewAfter expiry, Author/Reviewer, Accessibility, FAQ, Reciprocal Hreflang)
  3. Frontend TypeScript typecheck (`npx tsc --noEmit`) with temp artifact cleanup

Usage:
  python prepublish_gate.py [--strict-expiry]
"""

import json
import os
from pathlib import Path
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[4]
SKILL_DIR = REPO_ROOT / ".agents" / "skills" / "goploraa-journal-desk"
FRONTEND_DIR = REPO_ROOT / "frontend"
JOURNAL_DIR = FRONTEND_DIR / "content" / "journal"


def check_localization_configs() -> tuple[bool, str]:
    ref_dir = SKILL_DIR / "references"
    tiers_path = ref_dir / "country_tiers.json"
    loc_path = ref_dir / "localization.json"
    quota_path = ref_dir / "daily_quota_rules.json"
    try:
        tiers = json.loads(tiers_path.read_text(encoding="utf-8"))
        loc = json.loads(loc_path.read_text(encoding="utf-8"))
        quota = json.loads(quota_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, f"JSON parse error: {exc}"

    expected = (
        set(tiers["tier_1_core"])
        | set(tiers["tier_1_high_income_additions"])
        | set(tiers["tier_2"])
        | set(tiers["tier_3_priority_80_pct"])
    )
    actual = {c["code"] for c in loc.get("countries", [])}
    if expected != actual:
        return False, f"Country mismatch: missing={sorted(expected - actual)} extra={sorted(actual - expected)}"

    daily_total = quota.get("daily_target", {}).get("total", 0)
    return True, (
        f"Verified {len(actual)} countries (T1={len(tiers['tier_1_core'])+len(tiers['tier_1_high_income_additions'])}, "
        f"T2={len(tiers['tier_2'])}, T3={len(tiers['tier_3_priority_80_pct'])}) + Rule 25 quota={daily_total}/day"
    )


def run_markdown_audit(strict_expiry: bool) -> tuple[bool, str]:
    validator = SKILL_DIR / "scripts" / "validate_journal_post.py"
    cmd = [sys.executable, str(validator)]
    if strict_expiry:
        cmd.append("--strict-expiry")
    cmd.extend([str(JOURNAL_DIR / "*.md"), str(JOURNAL_DIR / "*" / "*.md")])
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    output = (proc.stdout or "") + (proc.stderr or "")
    print(output)
    return proc.returncode == 0, f"exit={proc.returncode}"


def run_typescript_check() -> tuple[bool, str]:
    cmd = ["npx.cmd" if os.name == "nt" else "npx", "tsc", "--noEmit"]
    proc = subprocess.run(
        cmd,
        cwd=str(FRONTEND_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    tsbuildinfo = FRONTEND_DIR / "tsconfig.tsbuildinfo"
    if tsbuildinfo.exists():
        try:
            tsbuildinfo.unlink()
        except OSError:
            pass
    output = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode != 0:
        print(output)
        return False, f"tsc failed (exit={proc.returncode})"
    return True, "0 TypeScript errors"


def main():
    strict_expiry = "--strict-expiry" in sys.argv[1:]
    print("===================================================================")
    print("  GOPLORAA JOURNAL UNIFIED PRE-PUBLISH GATE (MERGED RULE 16 + 17)  ")
    print("===================================================================\n")

    checks = []

    ok_cfg, msg_cfg = check_localization_configs()
    checks.append(("1. Localization & 152-Country Config", ok_cfg, msg_cfg))

    ok_md, msg_md = run_markdown_audit(strict_expiry)
    checks.append(("2. 23-Rule Markdown, Hreflang, FAQ, Slug & Link Audit", ok_md, msg_md))

    ok_ts, msg_ts = run_typescript_check()
    checks.append(("3. Next.js TypeScript Check (npx tsc --noEmit)", ok_ts, msg_ts))

    print("===================================================================")
    print("                       FINAL GATE SUMMARY                          ")
    print("===================================================================")
    all_ok = True
    for name, ok, detail in checks:
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_ok = False
        print(f"[{status}] {name}: {detail}")

    print("-------------------------------------------------------------------")
    if all_ok:
        print("PRE-PUBLISH GATE: PASSED (Ready for Approval & Push)")
        sys.exit(0)
    else:
        print("PRE-PUBLISH GATE: FAILED (Fix reported errors before publishing)")
        sys.exit(1)


if __name__ == "__main__":
    main()
