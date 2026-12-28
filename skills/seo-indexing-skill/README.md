# SEO Indexing Skill (`seo-indexing-skill` — v1.1.0, 103 Features)

Goploraa's permanent **103-feature** indexing protection, strict HTTP status truth, canonical ownership, backend reliability, sitemap/schema/OG survival, deployment smoke verification, **7-day Search Console monitoring (91–100)**, and **localized bot/query/sitemap smoke gates (101–103)** skill.

## Ownership & Five-Skill Architecture

| Skill | Version | Features / Rules | Primary Ownership |
| :--- | :---: | :---: | :--- |
| **`seo-indexing-skill`** | **`1.1.0`** | **103 features** (1–90 + Monitoring 91–100 + Localized Smoke 101–103) | Canonical ownership, strict HTTP 404/200/503 truth, backend retries, sitemap/robots, schema/OG survival, deploy smoke, **7-day monitoring owner**, localized no-redirect & query-param ban |
| **`localization-skill`** | **`1.0.0`** | **80 features** | 17-to-200 language registry & Tier A/B/C/D readiness, Hybrid Detection, translation pipeline, variant locks, script caps, DB/API contracts |
| **`goploraa-growth-strategy-skill`** | **`1.1.0`** | **62 features** | Growth strategy, SWOT/TOWS, entity CTR, KPI realism, stop rules, **market wave rollout order (#61)** & **demand proof (#62)** |
| **`ux-ui-skill`** | **`1.4.0`** | **118 features** | Design system, responsive ergonomics, media budgets, zero-dash #114, UX monitoring #115, **locale banner/undo, 4-axis selector, RTL/CJK UI (#116–#118)** |
| **`goploraa-journal-desk`** | **`3.5.0`** | **41 rules + Monitoring 1–10** | Multilingual editorial pipeline, Discover Mode, Rule 39 itineraries, Rule 41 UX/Media & Indexing Gate, validation freeze |

All three skills share machine-readable configs with **zero conflicting thresholds** (verified by `scripts/validate_seo_indexing.py` and `goploraa-journal-desk/scripts/validate_journal_post.py`).

## When to Trigger

Load `seo-indexing-skill` before ANY of the following:
- Adding or modifying Next.js routes, `layout.tsx`, `loading.tsx`, `error.tsx`, `not-found.tsx`, `sitemap.ts`, `robots.ts`, `opengraph-image.tsx`, or `generateMetadata()`.
- Modifying `src/lib/api.ts`, `src/lib/seo.ts`, `src/lib/utils.ts`, or backend API error/404 responses.
- Running Neon database migrations affecting destinations, costs, or itineraries.
- Deploying to production on Vercel or clicking **Validate Fix** in Google Search Console.
- Running daily 7-day post-fix Search Console & Vercel monitoring checks.

## Directory Layout

- `SKILL.md` — Complete 100-feature specification (exact numbering 1–100) and 11 hard BLOCK rules.
- `README.md` — Overview, 3-skill closed-loop map, and usage triggers.
- `references/canonical_and_status_rules.md` — Groups 1–3 (Features 1–30).
- `references/sitemap_and_robots_rules.md` — Group 4 (Features 31–40).
- `references/schema_and_og_rules.md` — Groups 5–7 (Features 41–70).
- `references/deploy_smoke_and_monitoring.md` — Groups 8–10 (Features 71–100), daily monitoring template, and alarm thresholds.
- `references/audit_rules_and_thresholds.json` — Machine-readable thresholds, hard-fail flags, monitoring owner config, and per-feature validator mapping (`1` to `100`).
- `scripts/validate_seo_indexing.py` — Automated codebase, JSON, and cross-skill conflict validator + 100-feature coverage audit.
- `scripts/live_smoke_check.py` — Live 66-check production smoke test runner (saves results with commit & deployment ID).

## Quick Commands

```powershell
# 1. Run static SEO indexing validator & 100-feature coverage audit
python .agents/skills/seo-indexing-skill/scripts/validate_seo_indexing.py --repo-root .

# 2. Run live production smoke test after Vercel deployment READY
python .agents/skills/seo-indexing-skill/scripts/live_smoke_check.py --commit <sha> --deployment <dpl_id> --save Research/smoke_runs/
```
