# myskills

Personal Antigravity / AI Agent skills library.

## Included Skills

| Skill | Path | Description |
| :--- | :--- | :--- |
| **`goploraa-journal-desk`** | [`skills/goploraa-journal-desk/`](./skills/goploraa-journal-desk/SKILL.md) | End-to-end 41-rule multilingual editorial research (`v3.5.0`), 20-post/day cadence across 152 countries, 17 Tier-1 language packs, Discover & Rule 39 Itinerary gates, Rule 41 UX/Media & Indexing Gate, Journal Indexing Monitoring (1–10), and pre-publish validation + IndexNow distribution. |
| **`ux-ui-skill`** | [`skills/ux-ui-skill/`](./skills/ux-ui-skill/SKILL.md) | 115-rule UX/UI engineering (`v1.3.0`), design-system, responsive layout, media pipeline (`WebP`/`AVIF`/`WebM`/`MP4` + `cwebp`/`ffmpeg`), Google Discover + Journal UI integration (Features 99–110), Product Decision Overrides (Features 111–114), and UX Indexing Monitoring (Feature 115). |
| **`seo-indexing-skill`** | [`skills/seo-indexing-skill/`](./skills/seo-indexing-skill/SKILL.md) | 100-feature SEO indexing (`v1.0.0`), canonical ownership, strict HTTP status truth, backend failure classification, sitemap & robots protection, Open Graph survival, schema truth, itinerary uniqueness, deployment smoke verification, and 7-day Search Console monitoring (Features 91–100). |

## Shared Single Source of Truth

All three skills stay synchronized via [`skills/ux-ui-skill/references/audit_rules_and_thresholds.json`](./skills/ux-ui-skill/references/audit_rules_and_thresholds.json) (`v1.3.0`, 115 features) and [`skills/seo-indexing-skill/references/audit_rules_and_thresholds.json`](./skills/seo-indexing-skill/references/audit_rules_and_thresholds.json) (`v1.0.0`, 100 features). `goploraa-journal-desk/scripts/validate_journal_post.py` reads these thresholds directly and fails on any conflict.
