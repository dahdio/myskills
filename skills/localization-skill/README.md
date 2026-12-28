# Goploraa Localization Skill (`localization-skill` — v1.0.0)

**Version:** `1.0.0`  
**Feature Count:** **80 features** (exact numbered specification 1 to 80 across 8 groups)  
**Role:** Single owner of Goploraa's multi-language platform architecture (17 live Journal languages scaling selectively toward 200): language registry & readiness tiers (separate from market wave order), Hybrid Detection Model, 4-axis preference separation, translation pipeline & glossary, native quality gate, variant locks, script-aware SERP caps, Neon/Go API translation contracts, and per-language market readiness gates.

## Non-Overlapping 5-Skill Architecture

| Skill | Version | Features / Rules | Owns (Single Source of Truth) |
| :--- | :---: | :---: | :--- |
| **`localization-skill`** | **`1.0.0`** | **80 features** | Language registry, Tier A/B/C/D readiness, Hybrid Detection, translation pipeline, variant locks, script caps, DB/API localization, market readiness |
| **`goploraa-growth-strategy-skill`** | **`1.1.0`** | **62 features** | Growth strategy, SWOT/TOWS, entity CTR, KPI realism, stop rules, **market wave rollout order (#61)** & **demand proof gate (#62)** |
| **`seo-indexing-skill`** | **`1.1.0`** | **103 features** | Technical indexing, strict HTTP 404, 7-day Freeze/Monitoring (91–100), **localized bot/query/sitemap smoke gates (#101–#103)** |
| **`ux-ui-skill`** | **`1.4.0`** | **118 features** | Interface tokens, media, zero-dash #114, UX monitoring #115, **locale banner/undo bar, 4-axis selector, RTL/CJK UI (#116–#118)** |
| **`goploraa-journal-desk`** | **`3.5.0`** | **41 rules + Mon. 1–10** | Multilingual editorial quality, Rule 39 itinerary boxes, Rule 41 quality & indexing gate |

## Validation Command

```powershell
python .agents/skills/localization-skill/scripts/validate_localization.py
```

Verifies valid JSON across all 5 skills, exact 80-feature coverage, `languages_registry.json` readiness invariants (preventing English-only Neon rows from being marked translation-ready), variant-lock enforcement, and **0** cross-skill conflicts.
