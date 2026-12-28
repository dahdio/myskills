# Evidence, Baselines & SWOT/TOWS Governance (Features 1 to 20)

This manual governs **Features 1 to 20** of `goploraa-growth-strategy-skill` (`v1.0.0`).

---

## 1. Evidence & Truth Discipline (Features 1 to 10)

### Feature #1 — Evidence Source Required for Every Claim
Every strategic claim MUST cite its exact source:
- **GSC:** Google Search Console property `goploraa.com` (specify report tab + exact date window, e.g., `24h 12/27–12/28` vs. `7d 12/21–12/26`).
- **Vercel Runtime:** Deployment ID (`dpl_...`) + runtime error/log query window.
- **Live Smoke:** Output of `seo-indexing-skill/scripts/live_smoke_check.py` with commit SHA.
- **Neon Postgres:** Audited SQL row counts against project `blue-sun-47520718`.

### Features #2 & #5 — 7-Day Rolling Baseline vs. 1-Day Signal
- **Rule:** A single 24-hour jump (e.g., `~2,061` impressions on `12/27–12/28`) is strictly labeled an **early signal**, NEVER a confirmed breakout or sustained trend.
- **Confirmed trend threshold:** Minimum **7-day rolling baseline** comparison (same weekday span, self-traffic excluded).

### Feature #3 — Valid Denominator Rule for Indexed Ratio
- **BANNED:** Dividing `indexed` (`1,740`) by `indexed + not_indexed` (`2,252`) to claim `"77.3% indexed"`. Google Search Console's `not_indexed` pool mixes non-sitemap URLs, `noindex` exclusions, redirects, and discovered noise, so `1,740 / 2,252` is an invalid denominator.
- **REQUIRED:** Report raw counts separately: `Indexed: 1,740`, `Not indexed: 512 (Crawled 381, Discovered 121, 5xx 3, Noindex 3, Redirect 3, Alt Canonical 1)`, `Sitemap canonical URLs: 1,072`. Compute an indexed ratio ONLY against a verified, homogeneous denominator (e.g., sitemap-submitted URLs confirmed indexed inside Search Console Sitemaps filter).

### Feature #4 — Forecast Range With Explicit Assumptions
- **BANNED:** Guaranteed traffic or click promises (e.g., `"will jump from 6 to 30–60+ clicks/day"`).
- **REQUIRED:** Conservative / Base / Upside range stating:
  1. Current impression pool & position band,
  2. Assumed CTR band (per Feature #29),
  3. Assumed recrawl lag (typically 7–14 days),
  4. Key risk factors (AI Overviews, seasonal decay, competitor changes).

### Feature #6 — Self-Traffic Exclusion
- Explicitly call out and exclude owner/testing sessions (e.g., `Tanzania 70%` / `6` homepage clicks in Insights `12/21–12/26`) from all organic CTR, click-share, and geographic priority calculations.

### Features #7 & #8 — Page Group Reporting & Query-to-Page Pairing Proof
- Never judge Goploraa by a blended site average position or blended CTR.
- Always report by page group (`/itinerary/`, `/from/`, `/cost/`, `/journal/`, `/[lang]/journal/`, `/compare/`, `/attractions/`) and device (`Mobile` vs. `Desktop`).
- Before diagnosing low CTR, fetch the **live rendered `<title>` and `<meta description>`** of the exact URL ranking for each query (never guess from memory).

### Features #9 & #10 — Baseline Stamping & Correction Log
- Every repo strategy record in `Research/` MUST stamp: `Date`, `Production Commit SHA`, `Vercel Deployment ID`, and `Active Freeze Status`.
- Every revision to a prior metric, denominator, forecast, KPI, or release schedule MUST be appended to the document's **Correction Log** rather than silently edited.

---

## 2. SWOT & TOWS Governance (Features 11 to 20)

- **Authoritative Storage:** Repo `Research/` files (e.g., `Research/goploraa_swot_tows_2026_12_28.md`) are the permanent record. Chat messages and `.gemini/antigravity/brain/` artifacts are scratch only.
- **Required Fields per SWOT Quadrant:**
  - **Strength (`#11`):** Must cite live metric/proof.
  - **Weakness (`#12`):** Must name root cause (code, data, or infrastructure).
  - **Opportunity (`#13`):** Must cite observed market/query demand.
  - **Threat (`#14`):** Must specify concrete trigger and measurable impact.
- **Required Fields per TOWS Action (`#15–#17`):**
  - Target URL(s) or route template,
  - Target query cluster(s),
  - Baseline `Impressions`, `Position`, and `CTR`,
  - Concrete change + rollback/risk note,
  - Named `Owner` and explicit `Start Date`.
- **Mandatory Stop / Cut List (`#18`):** Every plan explicitly states what Goploraa will **STOP**, **EXIT**, or **PAUSE** so strategy volume never hides focus.
- **Priority Scoring (`#19`) & Freeze/Separation (`#20`):** Every move carries `Impact / Speed / Risk / Effort` and obeys the active `seo-indexing-skill` Validation Freeze and strict CTR vs. UX release separation.
