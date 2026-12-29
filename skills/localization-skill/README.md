# Goploraa Localization Skill (`localization-skill` — v1.3.0)

**Version:** `1.3.0`  
**Feature Count:** **90 features** (exact numbered specification 1 to 90 across 9 groups)  
**Role:** Single owner of Goploraa's multi-language platform architecture (17 live Journal languages scaling selectively toward 200): language registry & readiness tiers (separate from market wave order), Hybrid Detection Model, 4-axis preference separation, translation pipeline & glossary, native quality gate, variant locks, script-aware SERP caps, Neon/Go API translation contracts, per-language market readiness & engagement comparison (#81), 7 verified per-language market ecosystem profiles with completeness validation (#82–#89), and **Cross-Language Query-on-English Priority Queue (#90)**.

## Non-Overlapping 5-Skill Architecture

| Skill | Version | Features / Rules | Owns (Single Source of Truth) |
| :--- | :---: | :---: | :--- |
| **`localization-skill`** | **`1.3.0`** | **90 features** | Language registry, Tier A/B/C/D readiness, Hybrid Detection, translation pipeline, variant locks, script caps, DB/API localization, per-language engagement (#81), 7 market ecosystem profiles & completeness gate (#82–#89), **Cross-Language Query-on-English Priority Queue (#90)** |
| **`goploraa-growth-strategy-skill`** | **`1.4.0`** | **70 features** | Growth strategy, SWOT/TOWS, entity CTR, KPI realism, stop rules, market wave order (#61–#62), engagement funnel & 30-session floor (#63–#64), browser/search weighted reach, AI/social KPIs, affiliate RPM, consent bias (#65–#68), **single-day cliff triage (#69), device parity & non-owner CTR (#70)** |
| **`seo-indexing-skill`** | **`1.3.0`** | **109 features** | Technical indexing, strict HTTP 404, 7-day Freeze/Monitoring (91–100), localized smoke (#101–#103), Bing/IndexNow, local engines, AI crawler, UTM canonical (#104–#107), **internal link equity & orphan Page-1 guard (#108), GSC Validation Allowlist & recrawl-proof gate (#109)** |
| **`ux-ui-skill`** | **`1.7.0`** | **125 features** | Interface tokens, media, zero-dash #114, UX monitoring #115, locale/RTL UI (#116–#118), analytics/consent (#119–#120), secondary browser, equal-reject consent, affiliate trust, messaging OG share (#121–#124), **Footer/Nav Link Equity Cap (#125)** |
| **`goploraa-journal-desk`** | **`3.8.0`** | **44 rules + Mon. 1–10** | Multilingual editorial quality, Rule 39 itinerary boxes, Rule 41 quality & indexing gate, Rule 42 reading quality gate, Rule 43 market profile briefing check, **Rule 44 AI Overview Single-Fact Zero-Click Filter** |

## Validation Command

```powershell
python .agents/skills/localization-skill/scripts/validate_localization.py
```

Verifies valid JSON across all 5 skills, exact 90-feature coverage, `languages_registry.json` readiness & 7-profile completeness invariants (verified StatCounter shares + wave launch gates for `ko`/`ja`/`de`/`fr`/`he`/`ar`/`zh`), Cross-Language Priority Queue (#90), variant-lock enforcement, and **0** cross-skill conflicts.
