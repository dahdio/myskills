# Market Allocation, Authority, Revenue & Risk Governance (Features 31 to 60)

This manual governs **Features 31 to 60** of `goploraa-growth-strategy-skill` (`v1.0.0`).

---

## 1. Market & Editorial Allocation (Features 31 to 40)

- **Proven Language Weighting (`#31`):** Weight editorial output toward languages with verified organic clicks and Page-1 positions (`it`, `es`, `ja`, `sv`, `de`, `fr`, `nl`) rather than spreading effort blindly across zero-traction locales.
- **Dedicated Corridor Tracking (`#32`, `#33`):** Track **India Outbound** (`/from/india/*` + India regional itineraries) and **UK/EU Outbound** (`/from/uk/*`, `/from/germany/*`, EU localized Journal) as distinct cohorts separate from US head terms.
- **US Head Term Pause Rule (`#34`):** Pause active sprint cycles on positions `50–99` US head-term `/cost/*` (`/cost/italy`, `/cost/japan`, `/cost/thailand`, `/cost/switzerland`, `/cost/bali`) and generic global ticket queries (`anne-frank-house`, `notre-dame`, `wat-arun`) until domain authority and editorial referring domains rise.
- **Native Review Capacity Limit (`#35`):** Never publish faster in any language than available native/editorial verification capacity allows. Quality beats volume.
- **Trend Feeder & Evergreen Mix (`#36`, `#37`, `#39`, `#40`):**
  - Every timely/trend Journal article MUST link visibly via Rule 39 to indexable evergreen `/itinerary/`, `/cost/`, or `/from/` hubs.
  - Track the **Evergreen Click Mix** (% of non-owner clicks landing on evergreen routes vs. timely Journal posts) on a 7-day rolling basis.
  - Audit seasonal/storm/event posts on a fixed schedule for decay and `noindex` / `ephemeral` archival per `goploraa-journal-desk`.
- **Controlled Batch Limit (`#38`):** Cross-linked to `goploraa-journal-desk` Rule 41 — maximum **12 posts per backfill batch**, 100% Rule 41 pass, zero bulk blasts.

---

## 2. Authority, Revenue Path & Data Assets (Features 41 to 50)

- **Trip Cost Index Link Asset (`#41`, `#42`):** Maintain `/trip-cost-index` as Goploraa's flagship link-building asset backed by `140/140` Neon destinations, valid `Dataset` schema, `/methodology`, and proprietary `/terms#data-license`. Schedule quarterly original data briefings AFTER core CTR & UX sprints stabilize.
- **Authority Tracking (`#43`, `#44`):** Track monthly **brand search volume** (`goploraa`, `goploraa.com`) and **editorial referring domains** (quality + target URL, not raw spam links).
- **Revenue Path Tracking (`#45`, `#46`):** Measure the full monetization funnel by page group:
  `Search Impression -> Organic Click -> Engaged Session -> Affiliate Outbound Click (Aviasales / Hotels / Tours) -> Conversion / Revenue`.
  Never optimize for vanity impressions that cannot lead to an itinerary, cost plan, or booking action.
- **Fare & Cost Freshness Truth (`#47`, `#48`):**
  - **Fare Staleness Gate (`#47`):** Never put a flight fare in a `<title>` or `<meta description>` unless it matches the live rendered page fare AND has a verified refresh date.
  - **Cost Freshness Date (`#48`):** Keep visible data freshness/modified dates truthful and aligned with Neon updates.
- **Striker Lists (`#49`, `#50`):** Maintain live striker watchlists for:
  - `/compare/*` URLs ranking `#4–#25` (e.g., `/compare/goa-vs-kerala`, `/compare/new-zealand-vs-norway`)
  - Niche `/cost/*` URLs ranking `#5–#25` (e.g., `swiss-alps`, `okinawa`, `florida-keys`, `chile`, `san-diego`, `banff`, `qatar`, `lake-como`, `london`, `mallorca`, `canary-islands`).

---

## 3. Risk, Infrastructure & Measurement Gates (Features 51 to 60)

- **Validation Freeze Cross-Link (`#51`):** All freeze rules and Day 1–7 monitoring belong exclusively to `seo-indexing-skill` Features 91 to 100 (zero duplicated thresholds here).
- **Strict Release Separation (`#52`):** Never bundle CTR metadata changes with UX Phase 1A or structural layout changes in the same release.
- **Render Cold-Start Review at Day 8 (`#53`, `#54`, `#55`):**
  - Do **NOT** defer Render `plan: free` upgrade evaluation to Days 22–45 out of roadmap habit.
  - Review 7-day Vercel runtime fetch error rate per `1,000` requests (vs. `891` pre-fix baseline), cold-start frequency, and crawl-spike readiness explicitly at the **Day 8 review (Mon, Jan 4, 2027)** and decide upgrade vs. hold immediately based on live telemetry.
- **KPI Realism Standard (`#56`):** Every KPI row MUST specify: `Metric | Baseline | Realistic Target Range | Target Date | Owner | Measurement Source`.
- **Mandatory Review Cadence & Kill Rule (`#57`, `#58`, `#59`):**
  - **Day 7 Post-Sprint Review (`#57`):** Mandatory after every CTR, UX, or editorial sprint.
  - **Day 30 Market Allocation Review (`#58`):** Re-weight languages/corridors only on 28-day GSC + revenue-path evidence.
  - **Kill Rule (`#59`):** Stop scaling any sprint pattern that produces zero CTR or position lift after 14–21 days post-recrawl with `>= 50` impressions.
- **Four-Skill Conflict Check (`#60`):** `scripts/validate_growth_strategy.py` MUST pass with **0 conflicts** across `seo-indexing-skill`, `goploraa-journal-desk`, `ux-ui-skill`, and `goploraa-growth-strategy-skill`.
