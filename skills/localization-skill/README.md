# Goploraa Localization Skill (`localization-skill` — v1.2.0)

**Version:** `1.2.0`  
**Feature Count:** **89 features** (exact numbered specification 1 to 89 across 9 groups)  
**Role:** Single owner of Goploraa's multi-language platform architecture (17 live Journal languages scaling selectively toward 200): language registry & readiness tiers (separate from market wave order), Hybrid Detection Model, 4-axis preference separation, translation pipeline & glossary, native quality gate, variant locks, script-aware SERP caps, Neon/Go API translation contracts, per-language market readiness & engagement comparison (#81), and **7 verified per-language market ecosystem profiles (browser, search, AI, social, affiliate, payment trust, legal/privacy) with completeness validation (#82–#89)**.

## Non-Overlapping 5-Skill Architecture

| Skill | Version | Features / Rules | Owns (Single Source of Truth) |
| :--- | :---: | :---: | :--- |
| **`localization-skill`** | **`1.2.0`** | **89 features** | Language registry, Tier A/B/C/D readiness, Hybrid Detection, translation pipeline, variant locks, script caps, DB/API localization, per-language engagement (#81), **7 market ecosystem profiles & completeness gate (#82–#89)** |
| **`goploraa-growth-strategy-skill`** | **`1.3.0`** | **68 features** | Growth strategy, SWOT/TOWS, entity CTR, KPI realism, stop rules, market wave order (#61–#62), engagement funnel & 30-session floor (#63–#64), **browser/search weighted reach, AI/social KPIs, affiliate RPM/kill rules, consent bias KPI (#65–#68)** |
| **`seo-indexing-skill`** | **`1.2.0`** | **107 features** | Technical indexing, strict HTTP 404, 7-day Freeze/Monitoring (91–100), localized smoke (#101–#103), **Bing/IndexNow, local engines (Naver/Yandex/Baidu-blocked), AI crawler/citation, UTM canonical gates (#104–#107)** |
| **`ux-ui-skill`** | **`1.6.0`** | **124 features** | Interface tokens, media, zero-dash #114, UX monitoring #115, locale/RTL UI (#116–#118), analytics/consent tracking (#119–#120), **secondary browser rendering, local-language equal-reject consent, affiliate trust/no-fake-badge, messaging OG share gates (#121–#124)** |
| **`goploraa-journal-desk`** | **`3.7.0`** | **43 rules + Mon. 1–10** | Multilingual editorial quality, Rule 39 itinerary boxes, Rule 41 quality & indexing gate, Rule 42 reading quality gate, **Rule 43 market profile briefing check** |

## Validation Command

```powershell
python .agents/skills/localization-skill/scripts/validate_localization.py
```

Verifies valid JSON across all 5 skills, exact 89-feature coverage, `languages_registry.json` readiness & 7-profile completeness invariants (verified StatCounter shares + wave launch gates for `ko`/`ja`/`de`/`fr`/`he`/`ar`/`zh`), variant-lock enforcement, and **0** cross-skill conflicts.
