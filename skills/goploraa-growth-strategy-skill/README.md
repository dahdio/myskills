# Goploraa Growth Strategy Skill (`goploraa-growth-strategy-skill` — v1.0.0)

**Version:** `1.0.0`  
**Feature Count:** **60 features** (exact numbered specification 1 to 60 across 6 groups)  
**Role:** Single owner of Goploraa growth strategy truth — SWOT, TOWS, entity-mismatch-first CTR sprints, release separation, KPI realism, explicit stop rules, market allocation, Trip Cost Index authority asset, revenue path tracking, and Day 7 / Day 8 / Day 30 reviews.

## When to Use

Trigger this skill whenever you:
- Analyze Google Search Console performance, Impressions/CTR/Position splits, or Insights data
- Draft or update a SWOT or TOWS strategic plan (stored in repo `Research/`, never only in chat/brain artifacts)
- Scope a CTR metadata sprint (entity match first, cost proof second, verified fare proof third)
- Decide release sequencing (keeping CTR and UX releases strictly separate for clean 7-day measurement)
- Review Render infrastructure timing (Day 8 review), market/language allocation (Day 30 review), KPIs, or sprint kill rules

## Non-Overlapping Cross-Skill Architecture

| Skill | Version | Scope | Single Source Owned |
| :--- | :---: | :---: | :--- |
| **`seo-indexing-skill`** | `1.0.0` | 100 features | Technical indexing, status codes, canonicals, **7-Day Freeze & Monitoring (Features 91 to 100)** |
| **`goploraa-journal-desk`** | `3.5.0` | 41 rules | Editorial quality, 17 language packs, **Rule 39 Itinerary Funnel**, **Rule 41 Quality & Indexing Gate** |
| **`ux-ui-skill`** | `1.3.0` | 115 features | Interface, tokens, media, **Feature #114 Absolute Zero Dash**, **Feature #115 UX Monitoring** |
| **`goploraa-growth-strategy-skill`** | `1.0.0` | 60 features | **Growth strategy truth, SWOT/TOWS, entity mismatch CTR, release separation, KPI realism, stop rules** |

## Validation Command

```powershell
python .agents/skills/goploraa-growth-strategy-skill/scripts/validate_growth_strategy.py
```

Verifies:
1. Valid JSON across all 4 skills (`seo-indexing-skill`, `goploraa-journal-desk`, `ux-ui-skill`, `goploraa-growth-strategy-skill`)
2. Exact 60-feature coverage mapping (automated / manual / missing)
3. **0** cross-skill threshold or ownership conflicts
4. Repo `Research/` strategy records obey denominator, forecast, release-separation, and zero-dash rules
