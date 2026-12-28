# myskills

Personal Antigravity / AI Agent skills library.

## Included Skills

| Skill | Path | Description |
| :--- | :--- | :--- |
| **`goploraa-journal-desk`** | [`skills/goploraa-journal-desk/`](./skills/goploraa-journal-desk/SKILL.md) | End-to-end 41-rule multilingual editorial research (`v3.5.0`), 20-post/day cadence across 152 countries, 17 Tier-1 language packs, Discover & Rule 39 Itinerary gates, Rule 41 UX/Media & Indexing Gate, Journal Indexing Monitoring (1–10), and pre-publish validation + IndexNow distribution. |
| **`ux-ui-skill`** | [`skills/ux-ui-skill/`](./skills/ux-ui-skill/SKILL.md) | 115-rule UX/UI engineering (`v1.3.0`), design-system, responsive layout, media pipeline (`WebP`/`AVIF`/`WebM`/`MP4` + `cwebp`/`ffmpeg`), Google Discover + Journal UI integration (Features 99–110), Product Decision Overrides (Features 111–114), and UX Indexing Monitoring (Feature 115). |
| **`seo-indexing-skill`** | [`skills/seo-indexing-skill/`](./skills/seo-indexing-skill/SKILL.md) | 100-feature SEO indexing (`v1.0.0`), canonical ownership, strict HTTP status truth, backend failure classification, sitemap & robots protection, Open Graph survival, schema truth, itinerary uniqueness, deployment smoke verification, and 7-day Search Console monitoring (Features 91–100). |
| **`goploraa-growth-strategy-skill`** | [`skills/goploraa-growth-strategy-skill/`](./skills/goploraa-growth-strategy-skill/SKILL.md) | 60-feature growth strategy (`v1.0.0`), evidence & valid-denominator discipline, SWOT/TOWS governance, entity-mismatch-first CTR audit, strict CTR/UX release separation, KPI realism, stop/cut rules, market allocation, Trip Cost Index link asset, revenue path tracking, and Day 7 / Day 8 / Day 30 review gates. |

## Shared Single Source of Truth (Zero Duplicate Thresholds)

All four skills stay synchronized with zero conflicting or duplicated thresholds:
- [`skills/ux-ui-skill/references/audit_rules_and_thresholds.json`](./skills/ux-ui-skill/references/audit_rules_and_thresholds.json) (`v1.3.0`, 115 features — UI/Media/Zero-Dash/UX Monitoring owner)
- [`skills/seo-indexing-skill/references/audit_rules_and_thresholds.json`](./skills/seo-indexing-skill/references/audit_rules_and_thresholds.json) (`v1.0.0`, 100 features — Technical Indexing & 7-Day Freeze/Monitoring owner)
- [`skills/goploraa-journal-desk/references/daily_quota_rules.json`](./skills/goploraa-journal-desk/references/daily_quota_rules.json) (`v3.5.0`, 41 rules — Editorial & Rule 39/41 owner)
- [`skills/goploraa-growth-strategy-skill/references/audit_rules_and_thresholds.json`](./skills/goploraa-growth-strategy-skill/references/audit_rules_and_thresholds.json) (`v1.0.0`, 60 features — Growth Strategy, SWOT/TOWS, Entity CTR & KPI Realism owner)

Run `python skills/goploraa-growth-strategy-skill/scripts/validate_growth_strategy.py` to verify all four JSON configs and confirm `0` cross-skill conflicts.
