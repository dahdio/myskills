---
name: goploraa-growth-strategy-skill
description: >-
  70-feature growth strategy, evidence discipline, SWOT/TOWS governance, entity mismatch CTR audit,
  release separation, market wave rollout order, new language demand proof, engagement funnel
  tracking (GA4 + custom Neon, zero cost, no Clarity), 30-session sample floor & median-first
  reading rule, browser/search weighted market opportunity (#65), AI & social referral KPIs +
  account launch gate (#66), affiliate RPM by language & partner kill rule (#67), consent rate &
  analytics sample bias KPI (#68), single-day traffic cliff triage (#69), same query-page device
  parity & non-owner stripped CTR audit (#70), stop rules, Trip Cost Index link asset, revenue
  path tracking, and KPI realism skill for Goploraa (v1.4.0). Owns Goploraa growth strategy truth,
  market rollout order, and single-source analytics engagement/channel/revenue KPIs while
  delegating language platform & 7 market ecosystem profiles to localization-skill (v1.3.0),
  indexing monitoring, link equity & GSC allowlist to seo-indexing-skill (v1.3.0), editorial
  quality to goploraa-journal-desk (v3.8.0), and interface truth to ux-ui-skill (v1.7.0) with
  zero duplicate thresholds.
---

# Goploraa Growth Strategy Skill (`goploraa-growth-strategy-skill` — v1.4.0, 70 Features)

## Skill Identity & Ownership Boundary

1. **Name:** `goploraa-growth-strategy-skill` (`v1.4.0`)
2. **Total Features:** **70** (exact numbered specification 1 to 70 across 6 groups + Localization Market Order + Analytics Engagement Funnel + Multi-Channel Discovery, Affiliate RPM, Consent Bias, Cliff Triage & Device Parity)
3. **Purpose:** Enforce evidence-backed growth strategy, SWOT/TOWS governance, entity-mismatch-first CTR execution, strict release separation, realistic KPIs, explicit stop/cut lists, market wave rollout order, demand proof gates, engagement funnel tracking (GA4 + custom Neon, zero cost, no Clarity), 30-session sample floor & median-first verdicts, browser/search weighted opportunity, AI/social referral & affiliate RPM economics, consent sample-bias awareness, single-day cliff triage, same query-page device parity + non-owner CTR truth, and Day 7 / Day 8 / Day 30 review gates.
4. **Non-Overlapping 5-Skill Ownership Boundary:**
   - `localization-skill` (`v1.3.0`, 90 features) owns **language platform engineering, 17-to-200 language registry & Tier A/B/C/D readiness, Hybrid Detection, translation pipeline, variant locks, script caps, DB/API contracts, per-language engagement (#81), 7 verified market ecosystem profiles + completeness validator (#82–#89), and cross-language query-on-English priority queue (#90)**.
   - `seo-indexing-skill` (`v1.3.0`, 109 features) owns **technical indexing truth, status codes, canonicals, 7-day Validation Freeze & Monitoring (91–100), localized smoke gates (101–103), Bing/IndexNow, local search engines, AI crawler/citation, UTM canonical gates (104–107), internal link equity & orphan Page-1 guard (#108), and GSC Validation Allowlist / crawl velocity / recrawl-proof gate (#109)**.
   - `goploraa-journal-desk` (`v3.8.0`, 44 rules) owns **editorial quality truth, 17 language packs, Rule 39 itinerary boxes, Rule 41 UX/Media & Indexing Gate, Rule 42 Reading Quality Gate, Rule 43 Market Profile Briefing Check, and Rule 44 AI Overview Single-Fact Zero-Click Filter**.
   - `ux-ui-skill` (`v1.7.0`, 125 features) owns **interface truth, design tokens, media pipelines, Feature #114 Absolute Zero Dash, Feature #115 UX Monitoring, Locale Banner/Undo/4-Axis/RTL UI (116–118), Analytics/Consent Tracking (119–120), Secondary Browser / Equal-Reject Consent / Affiliate Trust / Messaging OG Share Gates (121–124), and Footer/Nav Link Equity Cap (#125)**.
   - `goploraa-growth-strategy-skill` (`v1.4.0`, 70 features) owns **growth strategy truth: SWOT, TOWS, entity mismatch diagnosis, CTR sprint sequencing, market wave rollout order (#61–#62), single-source engagement funnel & 30-session sample floor (#63–#64), browser/search weighted reach, AI/social referral KPIs, affiliate RPM/kill rules, consent sample-bias KPIs (#65–#68), single-day traffic cliff triage (#69), and same query-page device parity + non-owner stripped CTR (#70)**.
5. **Authoritative Record Rule:** Strategy documents (SWOT, TOWS, CTR sprint tickets, Day 7 / Day 8 / Day 30 reviews) MUST live inside the repository `Research/` folder and skill `references/`. Ephemeral brain/chat artifacts are **NOT** the authoritative record.
6. **Cross Links (Zero Duplicate Thresholds):**
   - `../localization-skill/references/audit_rules_and_thresholds.json` & `languages_registry.json` (Language Platform, Tiers A/B/C/D & Hybrid Detection)
   - `../seo-indexing-skill/references/audit_rules_and_thresholds.json` (Validation Freeze & Monitoring Features 91 to 100 + Localized Smoke 101 to 103)
   - `../goploraa-journal-desk/references/daily_quota_rules.json` (Rules 39 and 41 Editorial & Funnel Gate)
   - `../ux-ui-skill/references/audit_rules_and_thresholds.json` (Feature #114 Zero Dash, #115 UX Monitoring, #116–#118 Locale/RTL UI)

---

## Hard BLOCK Rules (Validator Auto-FAIL)

Any single violation below is a **HARD FAIL / BLOCK** on any growth plan, SWOT/TOWS report, or CTR sprint ticket:

1. Claim made without Search Console, Vercel runtime, live smoke, or Neon database proof.
2. One-day spike labeled a confirmed trend or breakout without a 7-day rolling baseline.
3. Indexed ratio computed using a mixed or invalid denominator (e.g., dividing indexed pages by `indexed + not_indexed` when sitemap and excluded pools differ).
4. Guaranteed click or traffic promise instead of an assumption-backed range.
5. Self-traffic (e.g., owner/testing sessions) mixed into organic growth judgment.
6. CTR sprint bundled into the same production deploy as UX Phase 1A or another template release (breaks 7-day causal measurement).
7. Any CTR sprint title proposing a fare claim without entity match first AND a live fare staleness check.
8. Any strategy plan missing an explicit Stop / Cut list or ignoring an active `seo-indexing-skill` Validation Freeze.
9. Any KPI missing baseline, target range, target date, owner, or measurement source.
10. Any cross-skill threshold conflict or duplicate threshold definition across SEO, Journal, UX, and Growth Strategy JSON files.

---

## Complete 60-Feature Specification (Exact Numbering 1 to 60)

### Group 1. Evidence and Truth (Features 1 to 10)
1. **Evidence source required for every claim:** Every strategic claim cites a verifiable source (`GSC`, `Vercel runtime`, `live_smoke_check.py`, or `Neon Postgres`).
2. **Seven day rolling baseline before breakout claim:** A breakout or sustained trend requires at least a 7-day rolling baseline comparison.
3. **Valid denominator rule for indexed ratio:** Report raw Search Console counts (`indexed`, `not indexed`, `sitemap URLs`); compute an indexed percentage ONLY against an explicitly verified, homogeneous known-URL denominator.
4. **Forecast range with assumptions, never guaranteed clicks:** Express expected outcomes as conservative-to-upside ranges with explicit position/CTR assumptions, never promises.
5. **One day spike labeled signal, not trend:** Any 24-hour impression or click jump is tagged as an early **signal** until confirmed across 7+ days.
6. **Self traffic exclusion from growth judgment:** Filter and explicitly call out owner/testing traffic (e.g., `Tanzania` homepage clicks) so it never skews organic CTR or geo allocation.
7. **Page group reporting, never site average alone:** Always segment metrics by page group (`/itinerary/`, `/from/`, `/cost/`, `/journal/`, `/[lang]/journal/`, `/compare/`, `/attractions/`) and device (`Mobile` vs. `Desktop`).
8. **Query and page pairing proof for CTR diagnosis:** Diagnose `0%` CTR only by inspecting exact query-to-URL pairs and live rendered `<title>` / `<meta description>` HTML.
9. **Date and commit and deployment recorded for every baseline:** Stamp every strategy snapshot with ISO date, git commit SHA, and Vercel deployment ID.
10. **Correction log when strategy claim changes:** Maintain an explicit **Correction Log** inside the repo strategy record whenever an earlier figure, priority, or forecast is revised.

### Group 2. SWOT and TOWS Governance (Features 11 to 20)
11. **Strength needs live proof:** Every Strength requires live Search Console, database, or production smoke evidence.
12. **Weakness needs root cause:** Every Weakness identifies the concrete technical, template, or data root cause (not vague symptoms).
13. **Opportunity needs market proof:** Every Opportunity cites observed impressions, rankings, or verified demand curves.
14. **Threat needs trigger and impact:** Every Threat specifies the concrete trigger mechanism and measurable business/ranking impact.
15. **TOWS move needs target URL and query:** Every TOWS action names exact target URL(s) or route pattern and target query cluster(s).
16. **TOWS move needs impressions, position, CTR baseline:** Every TOWS action records current impressions, average position, and CTR before execution.
17. **TOWS move needs owner and start date:** Every TOWS move assigns a clear owner and explicit calendar start date.
18. **Stop and cut list required in every plan:** Every strategic document includes explicit **STOP / PAUSE / EXIT** decisions to protect crawl budget and engineering focus.
19. **Priority score by impact, speed, risk, effort:** Rank initiatives transparently across `Impact`, `Speed`, `Risk`, and `Effort` so execution order is never buried under narrative volume.
20. **Roadmap date must respect freeze and release separation:** No roadmap milestone may violate an active Search Console Validation Freeze or bundle competing releases.

### Group 3. Entity Mismatch and CTR (Features 21 to 30)
21. **Query entity versus page entity audit:** Compare the exact destination/topic entity in top queries against the visible `<title>`, `<h1>`, and `<meta description>` of the ranking URL.
22. **Origin mismatch audit for from corridors:** Detect when an origin-specific `/from/[origin]/[slug]` page ranks for generic or wrong-origin flight queries (e.g., `/from/india/banff` ranking for `flight deals to banff`) and verify origin visibility before char 60.
23. **Duration mismatch audit for itinerary pages:** Detect duration mismatches (e.g., `chile itinerary 7 days` ranking `/itinerary/chile-5-days`) and clarify route scope plus extension guidance truthfully without faking day counts.
24. **Subdestination naming audit, example Galapagos and Langkawi and Great Barrier Reef:** Ensure marquee sub-destinations (`Galápagos` on `ecuador-3-days`, `Langkawi` on `india/malaysia`, `Great Barrier Reef` on `cairns-reef`) appear prominently at the start of visible SERP titles where accurate.
25. **Currency and airport match for origin pages:** Verify that origin pages list accurate departure airports/hubs for that origin country only (no wrong-country hubs like `Riyadh` inside India hubs) and appropriate currency context.
26. **Title entity match before fare claim:** Enforce strict CTR hierarchy: **1) Entity & Origin match first, 2) Real daily/trip cost proof second, 3) Verified fare proof third**.
27. **Meta description answer match audit:** Ensure meta descriptions answer the primary query directly within `<= 155` characters with zero mid-word truncation and full compliance with UX Feature #114 (zero dash rule).
28. **Internal anchor text entity match:** Align internal links from Journal, Destination, and Hub pages to reinforce exact destination/origin entity signals.
29. **CTR target range realistic by position band:** Set CTR expectations strictly by observed Google position band (`#1–#3`: `5%–18%`; `#4–#6`: `2%–6%`; `#7–#10`: `0.8%–2.5%`; `#11+`: `< 0.8%`), never fantasy percentages.
30. **CTR release measured 7 days before next template change:** Isolate a CTR metadata release and measure it cleanly for **7 full days** before shipping UX or structural template changes on the same routes.

### Group 4. Market and Editorial Allocation (Features 31 to 40)
31. **Proven language weighting by clicks and position:** Allocate editorial capacity proportionally to languages demonstrating real organic clicks and Page-1 positions (`it`, `es`, `ja`, `sv`, `de`, `fr`, `nl`, etc.).
32. **India outbound cluster tracking:** Track India-outbound `/from/india/*` and regional itineraries as a dedicated growth cluster with its own impression/CTR/click baseline.
33. **EU outbound corridor tracking:** Track UK and EU outbound corridors (`/from/uk/*`, `/from/germany/*`, localized EU journal) separately from US head terms.
34. **US head term pause rule until authority rises:** Pause active sprint investment on positions `50–99` US head-term `/cost/*` and generic attraction ticket queries until domain authority and referring domains increase.
35. **Native review capacity limit per language:** Cap publishing velocity in each language strictly to available native/editorial quality review capacity.
36. **Trend feeder rule, trend post must funnel to evergreen page:** Every timely/trend Journal article must funnel traffic into an indexable evergreen `/itinerary/`, `/cost/`, or `/from/` hub via Rule 39.
37. **Evergreen click mix target tracking:** Track the share of organic clicks going to evergreen pages (`/itinerary/`, `/from/`, `/cost/`, `/compare/`, `/destinations/`) vs. perishable timely posts.
38. **Journal batch size limit with Rule 41 gate:** Enforce controlled small batches (e.g., max 12 backfill posts per batch) with 100% pass on `goploraa-journal-desk` Rule 41.
39. **Rule 39 funnel placement and click tracking:** Track Rule 39 itinerary box visibility (cross-linked to UX Phase 1A placement under verdict) and outbound clicks to itinerary pages.
40. **Seasonal decay and expiry review for timely posts:** Audit seasonal/storm/event posts on a fixed schedule for decay and `noindex` / `ephemeral` archival per `goploraa-journal-desk` Rules.

### Group 5. Authority, Revenue, Data Asset (Features 41 to 50)
41. **Trip Cost Index link asset plan:** Maintain `/trip-cost-index` as Goploraa's flagship linkable authority asset backed by all 140 verified Neon destinations.
42. **Data briefing with methodology and license link:** Every public data briefing cites `/methodology` and `/terms#data-license` alongside valid `Dataset` structured data.
43. **Brand search volume tracking:** Track branded queries (`goploraa`, `goploraa.com`) monthly as an independent authority and retention signal.
44. **Referring domain quality tracking:** Track new editorial referring domains and target landing URLs rather than raw link volume.
45. **Affiliate click tracking by page group:** Measure outbound partner clicks (e.g., Aviasales flights, hotel/tour partners) segmented by page group (`/from/`, `/itinerary/`, `/cost/`, `/journal/`).
46. **Revenue path tracking from search click to conversion:** Track the full funnel (`Search Impression -> Search Click -> Page Engagement -> Affiliate Click -> Conversion/Revenue`) rather than vanity impressions alone.
47. **Fare staleness check before title fare claim:** Never put a flight fare in a `<title>` or `<meta description>` unless it matches the live rendered page value AND has a verified freshness date.
48. **Cost data freshness date visible on page:** Ensure live cost and itinerary pages expose a truthful data refresh/modified date matching Neon/API data.
49. **Compare page striker list by position and impressions:** Maintain a tracked striker list of `/compare/*` URLs ranking positions `4–25` (e.g., `/compare/goa-vs-kerala`, `/compare/new-zealand-vs-norway`).
50. **Niche cost page striker list by position and impressions:** Maintain a tracked striker list of niche `/cost/*` URLs already ranking positions `5–25` (e.g., `swiss-alps`, `okinawa`, `florida-keys`, `chile`, `san-diego`, `banff`, `qatar`, `lake-como`, `london`, `mallorca`, `canary-islands`).

### Group 6. Risk, Infrastructure, Measurement (Features 51 to 60)
51. **Freeze compliance cross link SEO Features 91 to 100:** Defer all Freeze and 7-day monitoring rules to `seo-indexing-skill` Features 91 to 100 (zero duplicated thresholds).
52. **Release separation rule, CTR and UX separate:** Ship Day 8 Entity-Mismatch CTR changes and UX Phase 1A as **two strictly separate releases** separated by a 7-day clean measurement window.
53. **Render cold start risk review Day 8:** Review Render `plan: free` cold-start latency and 7-day error telemetry explicitly at the **Day 8 review** (not auto-deferred by roadmap habit) to decide immediate upgrade vs. hold.
54. **Runtime error rate per 1000 requests tracking:** Compare post-deploy Vercel runtime fetch and OG error rates per `1,000` requests against the pre-fix baseline (`891` fetch failures / `17+` OG 5xx in 7 days).
55. **Crawl spike readiness check:** Verify backend latency, ISR cache hit stability, and sitemap health whenever 7-day impressions expand `>= 2x`.
56. **KPI target needs baseline, range, date, owner, source:** Every KPI table row MUST contain `Baseline`, `Target Range`, `Target Date`, `Owner`, and `Measurement Source`.
57. **Day 7 review after every growth sprint:** Run a mandatory Day 7 evaluation after each CTR, UX, or editorial sprint before unlocking the next overlapping change.
58. **Day 30 review for market allocation change:** Re-weight language and corridor budgets only on a structured Day 30 review using 28-day Search Console + revenue-path data.
59. **Kill rule when sprint shows no CTR or position lift:** Define an explicit kill/pivot condition for every sprint (e.g., if a CTR batch shows zero lift after 14–21 days post-recrawl, stop scaling that pattern and re-diagnose intent/entity).
60. **Skill conflict check across SEO, journal, UX, localization, growth strategy:** Run `scripts/validate_growth_strategy.py` to confirm `0` JSON, ownership, or threshold conflicts across all five Goploraa skills.
61. **Market wave rollout order ownership (separate from Readiness Tier):** Own the locked market rollout sequence (**Wave 1 Pilot:** `it`, `he` · **Wave 2:** `es`, `ja`, `de`, `fr` · **Wave 3:** `sv` [signal watch], `nl`, `ko`, `zh` · **Wave 4:** `pt`, `ar` [variant proof required] · **Wave 5:** `da`, `fi`, `no`, `is` [Journal only until demand proof]), while delegating language engineering, registry tiers (A/B/C/D), and readiness gates to `localization-skill`. Never reorder waves without 28-day Search Console demand proof.
62. **New language demand proof gate:** Require verified 4-signal demand proof (GSC country demand, browser-language analytics, affiliate market coverage, and native reviewer capacity) before authorizing `localization-skill` to promote any Tier D future language beyond the initial 17.
63. **Engagement funnel tracking (GA4 plus custom Neon, zero cost, no Clarity):** Lock Goploraa's zero-cost dual analytics stack to **GA4 + custom Neon `analytics_events`** (explicitly **NO Microsoft Clarity** early-stage due to session-recording privacy and performance overhead; Cloudflare Web Analytics remains pageview-only). Track all 10 funnel events (`page_view` with lang/country/referrer, `engaged_heartbeat` every 15s while tab visible, `scroll_depth` 25/50/75/90%, `rule39_view`, `rule39_click`, `internal_click` to destination/cost/itinerary, `affiliate_click` with partner + placement, `lang_switch`, `page_exit` with session duration, and consent-gated `return_visit_7d`) and own the single-source funnel thresholds referenced by Journal Rule 42, UX #119–#120, and Localization #81.
64. **Small sample floor and median first engagement verdict rule:** Never judge article or template quality from single clicks (e.g., 1 click per article). Require at least **`30` distinct sessions per `(lang, template)` group** (`it/journal`, `ja/journal`, `es/journal`, `en/journal`, `*/itinerary`) before drawing any reading-time or scroll conclusion, and always evaluate **median engaged time** (`PERCENTILE_CONT(0.5)`) rather than average so idle tabs never distort verdicts. Good signals: median engaged `> 60s`, scroll `> 50%`, Rule 39 box view, internal click to itinerary/cost, affiliate click. Bad signals: exit `< 10s`, scroll `< 25%`, no second page.
65. **Browser and search secondary weighted market opportunity:** Weight market wave ROI by real verified country browser and secondary search engine shares from `localization-skill/references/languages_registry.json` (never global averages) — accounting for Japan desktop Edge (`26.36%` -> Bing leverage), Germany desktop Firefox (`18.80%`) + Ecosia, France desktop Firefox (`12.58%`) + Qwant, UK/US/Nordics/Japan high-spend iOS Safari (`24%–33%`), and Korea Naver + Samsung Internet (`8.60%`).
66. **AI referral and social referral KPI with account launch gate:** Track `ai_search` (`chatgpt.com`, `perplexity.ai`, `copilot.microsoft.com`, `gemini.google.com`, `claude.ai`) and `social` referral sessions, median engaged time, save/share rate, profile-to-site CTR, 72-hour social decay, and affiliate clicks separately from Google organic; run monthly wave-language AI prompt citation checks; enforce **Social Account Launch Gate** (no dedicated per-language social account until wave demand proof passes; reuse Journal cluster assets first).
67. **Affiliate revenue per 1000 sessions by language and partner kill rule:** Track affiliate click rate, outbound-to-booking conversion (when reported), refund/cancellation watch, partner EPC by market, and **Revenue per 1,000 sessions (`RPM`)** segmented by `(lang, template, placement, partner)`. Kill or replace underperforming partners after `>= 30` qualified clicks when EPC lags benchmark or checkout language/payment trust fails.
68. **Consent rate and analytics sample bias KPI by market:** Measure cookie opt-in consent rate (`Allow All` / `Analytics = ON`) per country/language alongside the delta between GA4 consented sessions and Neon cookieless aggregate sessions so strict opt-in markets (`DE`, `FR`, `IT`, `NL`, `GB`, `BR`) or tracking-prevention browsers (`Edge`, `Firefox`, `Brave`, `Safari ITP`) never get misdiagnosed as zero engagement.
69. **Single day traffic cliff triage (companion to #5 spike rule):** Any `>= 50%` single-day impression drop triggers a strict read-only 3-step check (`1. Vercel UTC error logs -> 2. Render sleep/deploy logs -> 3. next-day GSC rebound`) to classify `GSC reporting gap` vs. `infra outage` vs. `index drop` — **never panic-deploy during an active Validation Freeze**.
70. **Same query page device parity and true non owner CTR audit:** Never change Desktop or Mobile UX based on sitewide device averages — compare the **same top 20 query-page pairs** across Mobile vs. Desktop first. Always report both **Gross CTR** and **Non-Owner Stripped CTR**, and flag deep-page (`pos > 30`) `100%` CTR single clicks as suspected owner checks.

---

## Reference Manuals & Validator

- [evidence_and_tows_governance.md](./references/evidence_and_tows_governance.md) — Features 1 to 20 (Evidence, Baselines, Denominators, Forecasts, SWOT/TOWS Governance, Correction Log)
- [entity_mismatch_and_ctr.md](./references/entity_mismatch_and_ctr.md) — Features 21 to 30 (Entity-Match-First CTR Protocol, Position-Band CTR Ranges, Release Separation)
- [market_authority_and_risk.md](./references/market_authority_and_risk.md) — Features 31 to 60 (Market Allocation, Stop Rules, Trip Cost Index, Revenue Path, Render Day 8 Review, Kill Rules)
- [audit_rules_and_thresholds.json](./references/audit_rules_and_thresholds.json) — Machine-readable `v1.0.0` config, hard-fail flags, position-band CTR benchmarks, single-source cross-links, and 1–60 validator mapping
- [scripts/validate_growth_strategy.py](./scripts/validate_growth_strategy.py) — Automated 60-feature integrity, cross-skill 0-conflict check, and Research strategy record auditor
