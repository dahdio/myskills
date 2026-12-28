# Goploraa Growth Strategy Skill (`goploraa-growth-strategy-skill` — v1.1.0)

**Version:** `1.1.0`  
**Feature Count:** **62 features** (exact numbered specification 1 to 62)  
**Role:** Single owner of Goploraa growth strategy truth — SWOT, TOWS, entity-mismatch-first CTR sprints, release separation, KPI realism, explicit stop rules, **market wave rollout order (#61)**, **new language demand proof (#62)**, Trip Cost Index authority asset, revenue path tracking, and Day 7 / Day 8 / Day 30 reviews. *(Delegates all language engineering, registry tiers, Hybrid Detection, translation pipeline, and per-language checklists to `localization-skill` v1.0.0.)*

## When to Use

Trigger this skill whenever you:
- Analyze Google Search Console performance, Impressions/CTR/Position splits, or Insights data
- Draft or update a SWOT or TOWS strategic plan (stored in repo `Research/`, never only in chat/brain artifacts)
- Scope a CTR metadata sprint (entity match first, cost proof second, verified fare proof third)
- Decide release sequencing (keeping CTR and UX releases strictly separate for clean 7-day measurement)
- Review Render infrastructure timing (Day 8 review), market/language allocation (Day 30 review), KPIs, or sprint kill rules

## Non-Overlapping 5-Skill Architecture

| Skill | Version | Scope | Single Source Owned |
| :--- | :---: | :---: | :--- |
| **`localization-skill`** | **`1.0.0`** | **80 features** | Language registry & Tiers A/B/C/D, Hybrid Detection, translation pipeline, variant locks, script caps, DB/API contracts |
| **`goploraa-growth-strategy-skill`** | **`1.1.0`** | **62 features** | Growth strategy truth, SWOT/TOWS, entity CTR, release separation, KPI realism, stop rules, **market wave order (#61–#62)** |
| **`seo-indexing-skill`** | **`1.1.0`** | **103 features** | Technical indexing, strict 404, **7-Day Freeze & Monitoring (91–100)**, **localized smoke gates (101–103)** |
| **`ux-ui-skill`** | **`1.4.0`** | **118 features** | Interface, tokens, media, **Zero Dash (#114)**, **UX Monitoring (#115)**, **locale/RTL UI (#116–#118)** |
| **`goploraa-journal-desk`** | **`3.5.0`** | **41 rules** | Editorial quality, 17 language packs, **Rule 39 Itinerary Funnel**, **Rule 41 Quality & Indexing Gate** |

## Validation Command

```powershell
python .agents/skills/goploraa-growth-strategy-skill/scripts/validate_growth_strategy.py
```

Verifies:
1. Valid JSON across all 4 skills (`seo-indexing-skill`, `goploraa-journal-desk`, `ux-ui-skill`, `goploraa-growth-strategy-skill`)
2. Exact 60-feature coverage mapping (automated / manual / missing)
3. **0** cross-skill threshold or ownership conflicts
4. Repo `Research/` strategy records obey denominator, forecast, release-separation, and zero-dash rules
