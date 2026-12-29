# myskills

Personal Antigravity / AI Agent skills library.

## Included Skills (5-Skill Zero-Overlap Architecture)

| Skill | Version | Features / Rules | Path | Owns (Single Source of Truth) |
| :--- | :---: | :---: | :--- | :--- |
| **`localization-skill`** | **`1.2.0`** | **89 features** | [`skills/localization-skill/`](./skills/localization-skill/SKILL.md) | 17-to-200 language registry & Tier A/B/C/D readiness (separate from wave order), Hybrid Detection Model, 4-axis preference separation, translation pipeline & glossary, variant locks, script SERP caps, Neon/Go API contracts, per-language median engagement (#81), and 7 verified per-language market ecosystem profiles + completeness validator (#82–#89). |
| **`goploraa-growth-strategy-skill`** | **`1.3.0`** | **68 features** | [`skills/goploraa-growth-strategy-skill/`](./skills/goploraa-growth-strategy-skill/SKILL.md) | Evidence & valid-denominator discipline, SWOT/TOWS governance, entity-mismatch CTR sprints, strict release separation, KPI realism, stop/cut rules, market wave rollout order (#61–#62), engagement funnel & 30-session sample floor (#63–#64), browser/search weighted reach, AI/social referral KPIs, affiliate RPM/kill rules, and consent sample bias KPIs (#65–#68). |
| **`seo-indexing-skill`** | **`1.2.0`** | **107 features** | [`skills/seo-indexing-skill/`](./skills/seo-indexing-skill/SKILL.md) | Canonical ownership, strict HTTP 404/200/503 truth, backend retries, sitemap/robots/OG/schema survival, 7-day Search Console Freeze & Monitoring (91–100), localized bot/query/sitemap smoke gates (101–103), and Bing/IndexNow, local search engines (Naver/Yandex/Baidu-blocked), AI crawler/citation, and UTM canonical protection gates (104–107). |
| **`ux-ui-skill`** | **`1.6.0`** | **124 features** | [`skills/ux-ui-skill/`](./skills/ux-ui-skill/SKILL.md) | Design system, responsive ergonomics, media pipelines, Discover + Journal UI (99–110), Product Overrides (#111–#114 Zero Dash), UX Monitoring (#115), Zero-CLS Locale Banner/Undo, 4-Axis Selector & RTL/CJK UI (#116–#118), analytics/consent tracking (#119–#120), and secondary browser rendering, local-language equal-reject consent, affiliate trust/no-fake-badges, and messaging OG share gates (#121–#124). |
| **`goploraa-journal-desk`** | **`3.7.0`** | **43 rules + Mon. 1–10** | [`skills/goploraa-journal-desk/`](./skills/goploraa-journal-desk/SKILL.md) | Multilingual editorial research across 152 countries & 17 language packs, Rule 39 itinerary boxes, Rule 41 UX/Media & Indexing Gate, Rule 42 Reading Quality Gate, Rule 43 Market Profile Briefing Check, Journal Indexing Monitoring (1–10), IndexNow distribution. |

## Validation (Zero Duplicate Thresholds)

Run the validators to verify all 5 JSON configs and confirm `0` cross-skill conflicts:
```powershell
python skills/localization-skill/scripts/validate_localization.py
python skills/goploraa-growth-strategy-skill/scripts/validate_growth_strategy.py
```
