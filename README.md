# myskills

Personal Antigravity / AI Agent skills library.

## Included Skills

| Skill | Path | Description |
| :--- | :--- | :--- |
| **`goploraa-journal-desk`** | [`skills/goploraa-journal-desk/`](./skills/goploraa-journal-desk/SKILL.md) | End-to-end 41-rule multilingual editorial research, 20-post/day cadence across 152 countries, 17 Tier-1 language packs, Discover & Rule 39 Itinerary gates, Rule 41 UX/Media Gate, and pre-publish validation + IndexNow distribution. |
| **`ux-ui-skill`** | [`skills/ux-ui-skill/`](./skills/ux-ui-skill/SKILL.md) | 113-rule UX/UI engineering, design-system, responsive layout, media pipeline (`WebP`/`AVIF`/`WebM`/`MP4` + `cwebp`/`ffmpeg`), Google Discover + Journal UI integration (Features 99–110), and Product Decision Overrides (Features 111–113). |

## Shared Single Source of Truth

Both skills stay synchronized via [`skills/ux-ui-skill/references/audit_rules_and_thresholds.json`](./skills/ux-ui-skill/references/audit_rules_and_thresholds.json) (`v1.2.0`, 113 features). `goploraa-journal-desk/scripts/validate_journal_post.py` reads this file directly and fails on any threshold conflict.
