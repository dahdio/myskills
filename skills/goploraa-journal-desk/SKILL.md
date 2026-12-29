---
name: goploraa-journal-desk
description: >-
  End-to-end 44-rule multilingual editorial research, 20-post/day 4-cluster cadence across 152
  Tier 1/2/3 countries, 17 live Tier-1 language packs with regional hreflang and RTL number
  isolation, Hook+Curiosity+Payoff & Answer-First Discover copywriting, Sensitive/YMYL/Accessibility
  gates, freshness expiry, Rule 39 itinerary inclusion, Rule 41 UX/Media & Indexing Gate backed by
  ux-ui-skill and seo-indexing-skill single-source thresholds, Rule 42 Reading Quality Gate by
  median engaged time and scroll depth backed by goploraa-growth-strategy-skill (GA4 + custom Neon,
  no Clarity), Rule 43 Market Profile Briefing Check (browser, search/IndexNow, AI answer, social
  hook, affiliate partner, payment trust, legal disclosure) backed by localization-skill registry,
  Rule 44 AI Overview Single-Fact Zero-Click Filter, Journal Indexing Monitoring (1 to 10) with
  validation freeze enforcement, engagement/AI-citation learning loop, and unified pre-publish
  validation + IndexNow sibling distribution for The Goploraa Journal (v3.8.0).
---

# Goploraa Journal Desk (25-Rule Newsroom System)

Runs Goploraa's complete 6-stage multilingual editorial and real-world trend publishing system across
**152 countries** (all 29 Tier-1 countries via 16 primary language packs plus `zh`, 51 Tier-2, and
72 Tier-3 countries) with grounded Goploraa live API data, regional `hreflang`, Sensitive Topic &
YMYL gates, named author/reviewer accountability, freshness expiry dates, and a single-command
pre-publish gate.

## The 25 Permanent Rules

### Core Moat Rules (Unchanged)
- **Rule 1 (Human-in-the-loop gate):** Never push new briefings to `main` without explicit user
  approval (unless the user explicitly instructs to implement/publish immediately).
- **Rule 4 (Immutable verified data):** Pull destination costs, weather, visas, and WebP hero URLs
  from Goploraa's live API (`goploraa.onrender.com`), and verify breaking events against official
  primary sources (UKHSA, FSA, SELAE, GOV.UK, Europa.eu, official tourism boards).
- **Rule 5 (Live embedded Goploraa cards):** Every briefing embeds live `::destination[slug]` or
  `::destinations[a,b]` cards so prices and weather never rot.
- **Rule 6 (Hook + Curiosity Gap + Payoff headlines):** Every standard headline must pass all 3
  parts of the formula (sensitive topics use the calm factual tone under Rule 19).
- **Rule 10 (3-Point Goploraa Filter):** Only publish trends that pass Decision Impact, Goploraa
  Tie-In (2+ live cards/routes), and Official Source Verification.
- **Rule 11 (Localize, never raw-translate):** Use [localization.json](./references/localization.json)
  for currency, spelling, date format, units, origin airports, RTL mirroring (`ar`, `he`), and
  native keywords across Wave 1 (`en, es, de, fr, it, pt, nl`), Wave 2 (`ja, ko, zh, ar, he`), and
  Wave 3 (`da, fi, no/nb-NO, sv, is`).
- **Rule 13 (Structured GEO signals):** Every post includes a 60-Second Verdict, `verdictBullets`,
  comparison table, `updatedAt`, official `sources`, and `faq` JSON-LD for Google AI Overviews,
  ChatGPT Search, Perplexity, and Claude.

### Tightened Rules (Automated or Capped)
- **Rules 2 & 3 (Validator-Only Mechanical Enforcement):** Zero em-dashes (`U+2014`), zero escaped `\$`,
  and zero banned AI clichés across **English, Spanish, French, German, Italian, Portuguese, and
  Dutch** are enforced automatically by `validate_journal_post.py` with exact line numbers. Do not
  waste manual editorial time hunting them.
- **Rule 7 (Minimum Sample Rule on Engagement Loop):** Do **NOT** change headline or format strategy
  based on any post with **fewer than 300 sessions (views) OR fewer than 30 AI citations**. Ignore
  low-traffic noise.
- **Rule 8 (Trend-First Selection, Strict Tier Order & 20-Minute Stop Rule):**
  Research MUST start with live **Google Trends Trending Now** by country (`https://trends.google.com/trending?geo=<CC>&hours=4|24|48|168`), NEVER from pre-invented policy themes:
  1. **Strict Scan Order:** Scan **ALL 29 Tier 1 countries first**, then **ALL 51 Tier 2 countries**, then **at least 80% of Tier 3 (72 countries in `country_tiers.json`)**. No skipping Tier 1 to write policy filler.
  2. **All 4 Timeframes per Country:** Check **Past 4 hours (`hours=4`)**, **Past 24 hours (`hours=24`)**, **Past 48 hours (`hours=48`)**, and **Past 7 days (`hours=168`)** (via `fetch_google_trends.py --all-tiers --top-per-geo 20` plus live browser inspection on top Tier 1 geos like `US`, `AT`, `DE`, `GB`, `ES`, `JP`).
  3. **Exact Trend Fields Recorded:** Exact searched trend phrase, search volume (`20K+`, `1M+`, `5M+`), growth % (`1,000%`), status (`Active` vs `Lasted X hr`), news source (`ORF`, `NYT`, `ESPN`, `Bloomberg`), and high-interest region (e.g., `High interest in Carinthia`, `High interest in California`, `High interest in Vienna`).
  4. **Per-Country Ranking & Travelability Gate:** Sort by relevance, volume, and recency (`4h` Active at `20K+` beats `7d` at `20K+`; `7d` mega-trends at `5M+` stay on top). Give every top trend an honest Goploraa travel/tourism angle or **KILL it with an explicit reason** (kill pure non-travel noise like `supreme court`, `stock market open`, `irs refund`, `dividend`, `fahndung`, `goldpreis`, `nato`, `schulden` unless there is a direct travel safety/cost angle with an official source). Keep up to the **Top 20 travelable trends per country** in a ranked candidate pool.
  5. **1 Exact Trend Phrase = 1 Blog Post:** Every published post MUST map to **one exact searched trend phrase**, include that exact trend phrase in the title alongside Hook + Curiosity Gap + Payoff + Goploraa travel angle, and print full **Trend Proof** (`Geo | Window | Exact Phrase | Volume | Growth | Status | Source | High-Interest Region`) in the Approval Summary.
  6. **No Policy Filler Replacement:** No policy-filler topic (e.g. generic hotel tax clusters) may ever replace a higher-ranked `Active` live Google Trends breakout.
  7. **20-Minute Stop Rule:** Cap scanning at **20 minutes** and lock the highest-ranked `Active` travelable candidates.
- **Rule 9 (Global Trend Expansion & Post-Selection Ranking Clusters):**
  1. **Global Trend Detection (ONE Global Trend, Never Separate Duplicate Country Trends):**
     Trigger **Global Trend Expansion** whenever the same normalized entity/phrase is:
     - `Active` in **3 or more Tier 1 countries**, **OR**
     - Combined search volume across geos is **> 500,000 (`500K+`)**, **OR**
     - Ranked **#1 in any Tier 1 country at >= 100,000 (`100K+`)**.
  2. **Cross-Window & Cross-Geo Trend Proof Merge:**
     Merge all windows (`4h`, `24h`, `48h`, `7d`) and all geos into **ONE Combined Trend Proof block** (example: `clint eastwood` US 7d 5M+ + `clint eastwood movies` US 24h 1M+ + `clint eastwood` AT 48h 20K+ = **one global trend**, never 3 separate trends).
  3. **Max 5 Localized Posts per Drop / Max 10 per Day (Replaces Old Cap of 2):**
     - Expand a Global Trend to **max 5 localized posts per drop** (and **max 10 per day** across Morning + Evening drops), sharing one `translationGroup` family.
     - Every localized post MUST have a **different origin, language, currency, departure airports, live destination cards, and travel angle** (zero duplicates; e.g., Clint Eastwood: `en/US` California, `de/AT+DE` Hohenwerfen Castle, `es/ES` Tabernas Desert & Sad Hill, `fr/FR` Europe from Paris, `it/IT` Sergio Leone & Cinecitta).
     - Counts as **1 trend** for global ranking, while each localized post counts toward the **20-post drop quota** and **Tier quota** (e.g., Ranks `#1 to #5` = `Cluster A`, all Tier 1). Remaining languages/geos **roll forward** to the next run if still `Active`.
  4. **Sensitive Gate for Death & Disaster Global Trends:**
     Verify strictly from a **primary source** (family spokesperson, BBC, Reuters, AP, or official statement; never TikTok), use a respectful non-hype title, place ZERO affiliate strips above the verdict, treat private homes, ranches, funerals, and family details as non-travel content (focus ONLY on public places: filming locations, hometown public landmarks, museums, theatres, stadiums, public memorials), tag `"global-trend"` + `"Trending Now"`, and set `reviewAfter` within **72 hours** (`<= 3 days` from `publishedAt`).
  5. **Post-Selection Ranking Clusters (Not Pre-Invented Themes):**
     Clusters are **ONLY** how the final 20 selected posts are grouped AFTER Trend-First + Global Expansion selection for fast human approval:
     - **Cluster A:** Ranks `#1 to #5`
     - **Cluster B:** Ranks `#6 to #10`
     - **Cluster C:** Ranks `#11 to #15`
     - **Cluster D:** Ranks `#16 to #20`
- **Rule 12 (Native URL & Wave Rollout):** Clean localized paths (`/journal/`, `/de/journal/`,
  `/fr/journal/`, etc.). Publish English first for Gulf/Israel (Wave 2) and Nordics (Wave 3), then
  localize within 48h when a local trend spikes.
- **Rule 14 (Visible Affiliate Disclosure + Sensitive Placement):** Every affiliate strip displays
  a clear disclosure near the first link (`/disclosure`). On death, outbreak, disaster, or safety
  alert posts (`sensitiveTopic: true`), NEVER place an affiliate strip above or next to the
  verdict; place it strictly after the helpful advice, official sources, and FAQ.
- **Rule 15 (Full-Stack Distribution):** Generate Tier-1 Pinterest Pin blueprints (with captions,
  no uncaptioned baked text), a 35-second YouTube Short script, and newsletter blurbs.
- **Rule 16 (Merged Unified Pre-Publish Gate, absorbing old Rule 17):** Run ONE command
  (`prepublish_gate.py`) before approval: Python multilingual audit + TypeScript check + canonical/
  hreflang/FAQ/OG schema check + live Goploraa slug check + broken internal link check -> one PASS
  or FAIL report.
- **Rule 18 (Instant Post-Publish Indexing):** After push/deploy, ping IndexNow for all new or
  updated localized hubs and article URLs.

### Added Production Gates (Rules 19 to 24)
- **Rule 19 (Sensitive Topic Tone Gate):** Posts covering death, outbreaks, disasters, or crime
  set `sensitiveTopic: true`. No hype hooks, no affiliate strip above the helpful/sources section,
  explicit notice that private homes/ranches are NOT visitable (when relevant), and a respectful
  closing.
- **Rule 20 (YMYL & Regulated Topic Gate):** Health, visa, lottery, finance, and safety posts set
  `ymylCategory` and `ymylDisclaimer` with official source link, last checked date (`updatedAt`),
  `claimDeadline` if relevant, and plain non-advisory disclaimer. For lottery posts: never build a
  fake checker, always link to official SELAE (`loteriasyapuestas.es`), and include responsible play
  wording (`18+`).
- **Rule 21 (Freshness & Expiry Date):** Every post sets `reviewAfter` (`YYYY-MM-DD`): 7 days for
  outbreaks/alerts, exact official deadline for events (e.g., `2027-03-22` for El Gordo), 90 days
  for cost/seasonal guides. Past `reviewAfter`, the validator flags the post for refresh or `noindex`.
- **Rule 22 (Author, Reviewer & Corrections Accountability):** Every post sets a named human
  `author`, named `reviewer`, and `corrections` array (rendered visibly on the page and in `Article`
  JSON-LD `author` + `reviewedBy`).
- **Rule 23 (Accessibility & Media Check):** Validator enforces localized `heroAlt` (>= 15 chars,
  non-generic), descriptive link text (bans bare "click here" / "read more" / "here"), clean heading
  hierarchy (no H1 in body, no skipped H2 -> H4), and requires Pinterest image captions.
- **Rule 24 (Canonical, Reciprocal Hreflang, FAQ & OG Locale Validation):** Every `translationGroup`
  is cross-checked for unique canonicals, reciprocal `hreflang` pairs across regional Tier-1 codes
  (`en-US/CA/AU/NZ/GB/IE/SG/HK`, `de-DE/AT/CH/LU`, `fr-FR/BE/LU/CH/CA`, `it-IT/CH`, `nl-NL/BE`,
  `nb-NO`, `zh-Hant-HK`, `zh-Hans-SG`, `ar-QA/SA/AE`, `he-IL`, `x-default`), valid FAQ Q&A pairs,
  and matching Open Graph locale. For Japanese (`ja`), prefer romanized Japanese slugs (e.g.,
  `kaigai-ryoko-kankouzei-2027`) over pure English slugs for higher native CTR.
- **Rule 25 (Twice-Daily Trend-First Drop Cadence: 8:00 AM 20 Posts + 8:00 PM Relevance Audit & Fresh 20 Posts):**
  Full machine-readable schedule in [daily_quota_rules.json](./references/daily_quota_rules.json):
  - **Per-Drop Selection from Global Trend-First Candidate Pool (20 posts per drop, no partial waves):**
    1. Scan **ALL 29 Tier 1 countries first**, collect top 20 travelable trends per country into the Tier 1 pool, rank by volume/growth/recency, and pick the **top 12 Tier 1 posts (60%)**.
    2. Scan **ALL 51 Tier 2 countries**, rank the Tier 2 pool, and pick the **top 5 Tier 2 posts (25%)**.
    3. Scan **80%+ of Tier 3 (72 countries)**, rank the Tier 3 pool, and pick the **top 3 Tier 3 posts (15%)**.
    4. Group the selected 20 posts AFTER selection into 4 ranking approval clusters of 5: **Cluster A (`#1-5`)**, **Cluster B (`#6-10`)**, **Cluster C (`#11-15`)**, **Cluster D (`#16-20`)**. Remaining Active trends roll forward to the next drop.
  - **2 Daily Scheduled Drops (`Africa/Dar_es_Salaam`, Review-Branch Mode):**
    - **8:00 AM EAT (`05:00 UTC`) Morning Full Drop (20 posts):** Runs Trend-First Selection (`fetch_google_trends.py --all-tiers --top-per-geo 20` in strict Tier 1 -> Tier 2 -> Tier 3 order + live `4h/24h/48h/7d` Trending Now checks), maps 1 exact Active trend phrase -> 1 blog post across all 20 slots (`12 T1, 5 T2, 3 T3`), runs `prepublish_gate.py`, pushes to `journal/<YYYY-MM-DD>-morning`, and emails the 20-row Approval Summary (with exact `Trend Proof` per row) + 1-click GitHub PR link to `goplora2027@gmail.com`.
    - **8:00 PM EAT (`17:00 UTC`) Evening Relevance Audit + Fresh 20 Posts:**
      1. *Morning 10-to-12-Hour Relevance Audit:* Re-scans live Google Trends Trending Now and compares against the 08:00 AM morning batch, flagging every morning post as **STILL SURGING**, **STEADY**, or **FADED / NEEDS UPDATE**.
      2. *Fresh Evening Drop (20 new posts):* Pulls newly emerged Active trends from the past 10 to 12 hours plus still-Active rollover candidates from the Tier 1 -> Tier 2 -> Tier 3 pool (strictly deduplicated against existing + morning slugs), drafts another 20 trend-first briefings (`12 T1, 5 T2, 3 T3`), runs `prepublish_gate.py`, pushes to `journal/<YYYY-MM-DD>-evening`, and emails both the Morning Relevance Audit and the fresh 20-row Approval Summary + 1-click PR link.
  - **3-Day Tier-1 Locale Rotation (12 Tier-1 slots per drop across 17 locales):**
    - *Day 1 (Europe core):* `en, es, de, fr, it, pt, nl, sv, da, en-GB, en-US, ar`
    - *Day 2 (APAC, Gulf, Nordics):* `en, ja, ko, zh, ar, he, fi, no, is, en-SG, en-AU, de`
    - *Day 3 (Mixed winners):* `en, es, fr, de, it, ja, ar, pt, nl, ko, en-CA, en-NZ`
    - Caps per drop: **max 3 posts/locale**, **max 5 posts/translationGroup**.
  - **Hard Guardrails per Drop:**
    1. At least **7 of 20** posts born native (not translated from English).
    2. At least **14 of 20** include a live destination card in local currency.
    3. At least **4 distinct origin languages** across the 4 pillars.
    4. **Human Approval Gate:** Never merge to `main` or ping IndexNow until approved.
    5. **Indexing kill switch:** If 72h indexing rate drops below **70%** for 3 straight days, cap
       each drop to **15 posts**; if below **50%**, cap to **10 posts**.
    6. **Expiry Debt Gate (Rule 29):** Before writing ANY new drop, run `resolve_expiry_debt.py`. Count all posts already expired OR expiring within **72 hours** (`reviewAfter <= today + 3 days` and not `noindex: true`). If > **30 posts**, you MUST FIRST resolve debt (`--apply`: refresh evergreen `+90d` and set `noindex: true` on ephemeral) or cap new drop to max **9 evergreen posts**.
    7. **Anti-filler & Flexible Quota Rule (Rule 32):** Quota is a **ceiling, not a forced target** (`20` max normal drop, `8` minimum if quality is low, or custom user batch ceiling ONLY from candidates scoring `>= 65/100`). Never pad quota with generic weather, supermarket hours, live sports scores, or `< 65` filler.

### Editorial Filter Upgrade (Rules 26 to 32 — 100-Point Scoring Engine)
Every live Google Trends candidate MUST be scored by `scripts/score_editorial_candidates.py` (publish threshold **`>= 65 / 100`**) BEFORE drafting:
- **Rule 26 (Travel Intent Score, 0–30 pts; `< 15` = AUTO-KILL):** Phrase/topic must contain or imply a clear travel decision (`visa`, `MDAC`, `ETA`, `airport`+named hub, `border`, `driving rules`, `vignette`, `filming locations`, `travel budget`, `where to stay`, `alternative destination`, `entry fee`, `transport`, `holiday FX`). Auto-kill bare generic phrases (`vreme`, `clima`, `tiempo de mañana`, `weather tomorrow`, `météo demain`, `aéroport` alone, `hbo` alone without travel modifier, `cuba` alone, `supermercado abierto hoy`, `canada banks`).
- **Rule 27 (SERP Winnability Check, 0–20 pts):** Evaluate top-10 Google SERP type. If SERP is owned by weather widgets, live score boxes, official banks, or breaking-news-only carousels, **KILL**. Approve when travel guides, blogs, Reddit/forums, and comparison guides can rank.
- **Rule 28 (Lifespan & Expiry Class, 0–20 pts; Ephemeral Max 20%):**
  - `evergreen` (2027+, 90d+ `reviewAfter`: filming locations, driving rules, MDAC/visas, scenic routes, new airports): `16–20 pts`
  - `timely` (7–30 days: border congestion, snow warnings with warm alternatives, regional FX shifts): `10–14 pts`
  - `ephemeral` (<= 72 hours: supermarket open today, match score, tomorrow weather): `0–5 pts`, **max 20% of any drop**, and auto-`noindex` after `reviewAfter`.
- **Rule 29 (Expiry Debt Gate):** Run `python scripts/resolve_expiry_debt.py` BEFORE drafting. If > 30 posts expire within 72 hours, refresh evergreen assets and mark ephemeral posts `noindex: true` first.
- **Rule 30 (Destination Fit & Monetization, 0–10 pts):** Must naturally link live Goploraa `/destinations/`, `/cost/`, `/compare`, `/itinerary/`, or `/things-to-do/` with real tour, hotel, transport, eSIM, or insurance intent. Football match scores with no upcoming ticket/travel window = **KILL**.
- **Rule 31 (YMYL Risk Filter, `-10` Penalty or AUTO-KILL):** Finance, cyberattacks, military/Gulf conflict speculation, bank cash runs, and defence-site drone bans require an official primary source + unmistakable direct traveler action + zero speculation. If travel angle is forced, **AUTO-KILL**; if valid but high-risk YMYL, apply `-10` score penalty.
- **Rule 32 (Flexible Quota & 20% Volume Cap):** Trend Volume is capped at **20% of total score (`0–20 pts`)** so high-volume zero-intent queries never beat evergreen travel intent. Always print a **Killed Trends Audit** (with exact scores and kill reasons) alongside approved posts and banked rollover candidates.

### CTR Title Engine & Post-Publish Optimization (v3.1 — Rules 33 & 34)
- **Rule 33 (v3.1 SERP Outlier & 100-Point CTR Title Engine — `seoTitle` vs H1 `title`):**
  - Keep a longer, descriptive `title` as the on-page **`<h1>`** for SEO depth, and pair every post with a frontloaded, under-55–60-char **`seoTitle`** rendered as the `<title>` / `og:title` tag.
  - **Golden Formula:** `Explicit Keyword | Clear Benefit + Curiosity Loop` (frontload keyword + hook in the first 3–5 words so mobile SERP truncation never cuts the payoff).
  - **SERP Outlier Ideation:** Before finalizing `seoTitle`, study the top-10 ranking Google titles for the target keyword in that locale, extract winning outlier patterns (numbers, questions, traps, `vs`, official deadlines), draft 10 candidate variations, and pick the highest-scoring original title (never copy verbatim).
  - **100-Point CTR Title Rubric (`scripts/score_ctr_titles.py`, Publish Threshold `>= 75/100`):**
    1. Explicit keyword frontloaded (`0–25` pts)
    2. Curiosity loop: open question, trap, fine, `vs`, or concrete cost tension (`0–25` pts)
    3. Clear benefit: money saved, fine/denial avoided, cost/safety verdict (`0–20` pts)
    4. Niche travel power word (`trap`, `fine`, `mandatory`, `optional`, `denied`, `cheaper`, `save`, `avoid`, `safe`, `deadline`, localized equivalents) (`0–15` pts)
    5. Frontloaded & concise core length (`<= 55–60` visual SERP width) (`0–15` pts)
  - **Boring-Word Batch Cap:** Generic filler phrases (`guide`, `complete guide`, `real costs`, `travel budget`, and localized equivalents) MUST appear in **<= 20% of `seoTitle`s** in any batch.
  - **On-Page Blog SEO Basics:** Ensure every article keeps a clean H2/H3 Table of Contents structure (rendered automatically by `JournalArticleView`), keyword-matched localized `heroAlt`, natural people-first keyword placement, related internal links, and trusted external official sources.
- **Rule 34 (7-to-14-Day GSC CTR Monitor & Bottom-20% Rewrite Loop):**
  - Run `python scripts/monitor_ctr_rewrites.py --gsc-csv <export.csv>` 7 to 14 days after publish.
  - Never rewrite all titles blindly: target ONLY published posts with **`impressions >= 20` AND `CTR < 1.0%`** (prioritizing **positions 4 to 8**, where a stronger CTR title can lift rankings into top 1–2), capped at the **bottom 20%**.
  - Rewrite **ONLY `seoTitle`** (keep URL `slug` unchanged!), log the before/after in `Research/ctr_rewrite_log.jsonl`, and measure 7-day post-rewrite CTR lift.

### Google Discover Mode (v3.2 — Rules 35 to 38)
Every briefing, card, hero image, internal link cluster, and daily drop MUST pass **Discover Mode (Rules 35–38)** in `validate_journal_post.py` / `prepublish_gate.py`:
- **Rule 35 (Discover Eligibility, Answer-First Title, Card & Feed Gate):**
  - **Technical Eligibility:** Emit `max-image-preview:large`, serve a `1280x720` JPEG `og:image` (`/api/og-jpg?src=<heroWebp>`) while keeping fast `.webp` (`1280x720`) on-page, and render `Article` JSON-LD with author `Person` URL (`/authors/david-h`), `reviewedBy` Person URL (`/authors/elena-r`), publisher `Organization` + `logo`, and true `datePublished` / `dateModified` (no fake date refresh).
  - **Card Rule:** Journal cards display `discoverTitle || seoTitle` as card title (never duplicating a verbose H1) and 1 concise verdict bullet (`verdictBullets[0]`) as card excerpt.
  - **Answer-First Discover Title (`discoverTitle` + `seoTitle`):** Ban mystery-only `Trap?` / `Falle?` / `함정?` / `罠？` / `陷阱？` headlines and clickbait (`You Won't Believe`, `Shocking`, `Secret`, `Must See`). State the concrete rule, date, or cost verdict directly (e.g., `SIA & Scoot Power Bank Ban 2027: 100Wh Max, No Charging`) and answer it in the excerpt and first 100 words.
  - **Main Feed vs. Archive Curation:** Main `/journal` and `/<lang>/journal` feeds display **only indexed evergreen / fresh-timely posts (`reviewAfter > today + 7d`)**. Ephemeral, `noindex`, expired, storm/disaster, live-match, celebrity-gossip, and lottery-result posts are isolated into the Archive toggle (and excluded from the main sitemap when `noindex` or `ephemeral`). Featured slot requires `editorialScore >= 85`, `lifespanClass: "evergreen"`, and Image Match pass. Pillar balance cap: max 30% `head-to-head`, max 20% sport/football.
- **Rule 36 (Image Match, Hero Reuse Cap & Performance Gate):**
  - Hero `heroImage` MUST be `.webp` (`>= 1280x720`, `< 200KB` target, explicit `width`/`height` for LCP `< 2.5s` & zero CLS), match a real destination in `relatedDestinations`/slug (no generic skyline mismatches), and have a place-specific `heroAlt >= 15` chars.
  - **Hero Reuse Cap:** Reusing the exact same `heroImage` URL **`> 2` times per drop = HARD FAIL**.
- **Rule 37 (Topical Internal Link Clusters & Zero-Orphan Gate):**
  - Every post MUST include **`>= 3` internal links** AND **`>= 1` link to a hub/pillar page** (`/journal`, `/trip-cost-index`, `/compare`, `/explore`, `/best-places`). Organize drops into coherent evergreen topical clusters (`Jan-Apr Seasonal`, `Real Costs`, `Visa & Entry`, `Aviation & Driving Rules`) rather than unrelated breaking news hooks.
- **Rule 38 (Discover Anti-Churn Daily Cap — Max 20/Day Total & Language Discipline):**
  - **Hard Cap: Maximum 20 indexed posts/day total** (Discover punishes scaled churn — NEVER ship 30+ posts in one day!).
  - No auto-publish without human approval, no fake date refreshes, and prioritize strengthening core EN/ES/DE/FR/IT topical clusters before expanding minor locales on one-off news hooks.

### Itinerary Inclusion & CTR Learning Loop (v3.3 — Rules 39 & 40)
- **Rule 39 (Itinerary Inclusion — Mandatory Hard Gate for All Posts `>= 2026-12-28`):**
  Every journal briefing MUST connect readers and Google authority directly into Goploraa's Page-1 `/itinerary/[place]-3-days` and `/itinerary/[place]-5-days` hubs (hard FAIL in `validate_journal_post.py` if missing):
  1. **Mandatory Itinerary Links (`>= 2`):** Every indexed post MUST include at least **1x `-3-days`** AND **1x `-5-days`** link for its primary destination in `relatedDestinations` (if a place has no itinerary page yet, link the nearest hub itinerary AND report the missing itinerary to create first—no journal post without an itinerary home).
  2. **Live-API Itinerary Data Box:** Include a grounded Itinerary Data Box (and automatic frontend live card via `JournalArticleView`) showing Place, live API 3-day total, cost/day, 5-day total, Day 1–3 route, best month, and 1 trap to avoid. NEVER invent costs; journal daily cost MUST match the linked itinerary page's live API figure 1:1.
  3. **Upgraded Internal Link Minimum (`>= 5` total):** Old minimum `>= 3` is upgraded to **`>= 5` internal links**: `>= 2` itinerary links (3-day + 5-day) + `>= 1` destination hub (`/destinations/`) + `>= 1` cost/compare (`/cost/` or `/compare`) + `>= 1` journal/index hub (`/journal` or `/trip-cost-index`).
  4. **Descriptive Anchor Text:** Anchor text MUST include place + duration + cost/day (e.g., `[Thailand 3-Day Itinerary, $138/Day](/itinerary/thailand-3-days)` or localized equivalent). Generic anchors (`click here`, `read more`, `3-day plan`) = **HARD FAIL**.
  5. **Reciprocal Link & Schema Pairing:** Every `/itinerary/[slug]` page automatically links back to matching evergreen journal briefings (no one-way orphan links). Journal `Article` JSON-LD emits `about`/`mentions` `TouristTrip` itinerary URLs; Itinerary `TouristTrip` JSON-LD emits `mentions` linking matching evergreen `Article` URLs.
  6. **Approval Table Requirement:** Every Approval Summary table MUST include **`Itinerary Links`** and **`Cost Match (YES/NO)`** columns.
  7. **Top 10 Priority Itinerary Hubs (Always Link First):** `bolivia-3-days`, `thailand-3-days`, `melbourne-5-days`, `belize-3-days`, `ecuador-3-days` (Galápagos), `philippines-3-days`, `scotland-5-days`, `uzbekistan-3-days`, `jamaica-3-days`, `banff-3-days`.
- **Rule 40 (Weekly Itinerary CTR Learning Loop):**
  - Every week, run `python scripts/monitor_ctr_rewrites.py --mode itinerary --gsc-csv <export.csv>` (or `--mode all`).
  - Target `/itinerary/` URLs with **`impressions >= 20`, `position 4.0–10.0`, and `CTR < 2.0%`**.
  - Rewrite ONLY answer-first `seoTitle` (`<= 60` chars), verdict-first meta description (`<= 155` chars), and first-100-words summary using live API cost/day, route, best month, and 1 trap—NEVER alter `slug` or `canonical`, and log every rewrite to `Research/ctr_rewrite_log.jsonl`.

### Cross-Skill UX & Media Gate (v3.4 — Rule 41 Reverse Integration with `ux-ui-skill`)
- **Rule 41 (UX / Media Gate — Mandatory Before Publish, Single Source of Truth):**
  Before publishing ANY journal briefing or drop, load `../ux-ui-skill/SKILL.md` (and its media, card, and layout references) and enforce all shared thresholds from **`../ux-ui-skill/references/audit_rules_and_thresholds.json`** (zero duplicate/conflicting numbers; if `daily_quota_rules.json` and `audit_rules_and_thresholds.json` disagree, `validate_journal_post.py` **FAILS** immediately and reports the conflict):
  1. **Media Gate (from `ux-ui-skill`):**
     - On-page hero MUST be **WebP `1280x720`, `< 200 KB`, `q 75–82`**, `heroAlt >= 15` chars place-specific, filename/path contains place, reuse **`<= 2`** per drop.
     - `og:image` MUST be **`1280x720` JPG** (NEVER WebP OG).
     - Card image MUST be **`800x450` WebP `< 80 KB`**.
     - Video (if included) MUST ship **WebM + MP4 (iOS fallback)**, `1280x720` WebP `poster`, `muted playsinline`, `.vtt`/`.srt` captions for speech, and `< 5 MB` hero loop. **GIF and PNG photos are BANNED.**
     - On failure: **DO NOT PUBLISH** — convert assets first using exact `cwebp` / `ffmpeg` commands from `../ux-ui-skill/references/media_images_and_video.md`.
  2. **Card + Layout Gate:**
     - Card title = `discoverTitle || seoTitle`, card excerpt = `verdictBullets[0]`, image `aspect-ratio: 16/9` with explicit `width`/`height` (zero CLS).
     - Mobile (`390px`): tap target `>= 48px`, card title `20px`, body `16px`, card padding `16px`, title-excerpt gap `8px`.
     - Desktop (`1440px`): tap target `>= 44px`, card padding `24px`.
     - Borderless discipline: card border OR `6–8%` hairline row divider, never double borders.
  3. **Article Page Gate:**
     - Body `16px / 1.5`, headings `>= 1.5x` body with `1.2` line-height, max `4–5` type sizes, `4/8/16/24/32` spacing scale.
     - WCAG contrast: body `>= 4.5:1`, muted `>= 4.5:1`, placeholder `>= 4.5:1`, input/UI borders `>= 3:1`.
     - Focus ring `2px` + offset on all links/buttons (never `outline: none`).
     - Visible byline with `/authors/david-h` + `/authors/elena-r` links; Rule 39 Itinerary Data Box visible/accessible above fold on mobile (not buried at bottom); verdict/comparison tables MUST stack into cards `< 640px` (zero horizontal scroll).
  4. **Performance Gate:**
     - Mobile `LCP < 2.5s`, hero `loading="eager" fetchpriority="high"`, below-fold `loading="lazy"`, shape-matched skeletons with zero CLS.
     - No `4000px` hero uploads, no PNG photos, no sound autoplay, max 1 autoplaying video per screen.
  5. **Accessibility Gate:**
     - Place-specific alt text, clean heading hierarchy (`1` H1, zero skipped levels), labels under icons, action-specific button labels, disabled buttons explain why, blur-then-live form error validation.
  6. **Absolute Zero Dash Copy Gate (UX Feature #114 — HARD FAIL, No Warning Level):**
     - **ZERO em dashes (`—`), ZERO en dashes (`–`), and ZERO hyphens (`-`) anywhere in visible copy:** `title`, `seoTitle`, `discoverTitle`, `og:title`, `subtitle`, `excerpt`, `heroAlt`, `verdictSummary`, `verdictBullets`, FAQ Q&A, headings, body prose (including compound words), tables, Rule 39 itinerary box, and card copy.
     - Rewrite every compound and range in plain words (`well known`, `follow up`, `check in`, `power bank`, `60 second verdict`, `midrange`, `3 day`, `real cost per day`, `$80 to $110`, `Day 1 to Day 3`, colon/comma/period for pauses).
     - Ignore ONLY strictly functional exceptions: URLs/slugs, code blocks/inline code/CSS/filenames/JSON keys, emails/technical IDs, negative numbers, legal hyphenated proper names, and markdown link/image targets.
     - `validate_journal_post.py` **HARD FAILS** publish on any visible `—`, `–`, or `-` and reports the exact line number and rewrite suggestion.
  7. **SEO Indexing Protection Gate (Cross-Linked to `../seo-indexing-skill/SKILL.md` v1.0.0 — HARD FAIL):**
     - **Thin Post Rule:** Any trend spin off with boilerplate template text (`Use the headline as your trip brief`) and no unique verified answer MUST receive `noindex: true` before publish OR be rewritten with verified facts and real costs. Never publish 28 near duplicate posts hoping Google picks one.
     - **Canonical & Locale Rule:** Each locale post canonical points strictly to itself (`/[lang]/journal/[slug]`), hreflang sets must be reciprocal, and missing locale versions must never canonicalize to the English homepage or English post unless explicitly documented.
     - **Noindex Hygiene Rule:** Any `noindex: true` post is excluded from `sitemap.xml`, `/sitemap`, the main `/journal` feed, related reading cards, and internal promotion (Archive toggle may show it only with a clear Archive label).
     - **OG & Title Rule:** Journal OG routes must pass symbol sanitization (`≈`, `₪`, `₩`, `₹`, `฿`, `₫`) and fallback tests (zero HTTP `500`); `title`, `seoTitle`, `discoverTitle`, and `excerpt` pass the no dash rule, length rule, and live API cost truth rule.
     - **Internal Link Rule:** Journal posts link ONLY to indexable HTTP `200` canonical itinerary and destination URLs. Never link a `noindex` post as related reading and never link an invalid slug.
     - **Schema Truth Rule:** Article schema `author` URL (`/authors/david-h`), `reviewedBy` URL (`/authors/elena-r`), Rule 39 itinerary `about`/`mentions` URLs, `image` URL, and any Dataset `license` URL must all resolve HTTP `200` and match the visible page.
     - **Publish Batch Rule:** Any bulk title change, bulk `noindex` change, or bulk rewrite requires a batch plan and Search Console baseline. Zero mass churn on zero impression pages in one blast.

### Journal Indexing Monitoring (v3.5.0 — Cross-Link `seo-indexing-skill` Features 91 to 100 Owner)
Single monitoring owner: **`../seo-indexing-skill/references/audit_rules_and_thresholds.json`** (zero conflicting thresholds; Rule 41 **HARD FAILS** on any validation freeze breach):
1. **Daily journal indexed count and crawled not indexed sample:** Track Search Console journal indexed and crawled not indexed counts daily during the 7 day window.
2. **Daily noindex exclusion count:** Record rising `noindex` exclusions from intentional storm/boilerplate posts as expected, never an alarm.
3. **Daily main feed check:** Confirm `/journal` and `/<lang>/journal` main feeds render evergreen indexable posts only, Archive toggle labels are clear, and featured score `>= 85` + balance caps (`30%` head to head, `20%` sport) hold.
4. **Daily sitemap check:** Confirm `sitemap.xml` and `/sitemap` include indexable journal URLs only and exclude all `noindex` / ephemeral posts.
5. **Daily Rule 39 link sample:** Verify sampled journal Rule 39 itinerary links resolve HTTP `200` and self canonical.
6. **Daily OG sample:** Verify English and localized journal OG images return HTTP `200` valid image with zero HTTP `500`.
7. **Validation freeze (HARD FAIL on breach):** During active Search Console validation, **NO bulk title change, NO bulk rewrite, NO bulk `noindex`, and NO bulk backfill**.
8. **Small quality batch exception:** New publishing during validation is restricted to small high-quality batches passing the full Rule 41 gate (no dash, real live API cost, visible author, Rule 39 box, verified facts).
9. **Journal alarms (same-day action):** Any valid journal post returning `404` or `500`, any invalid journal slug returning `200` (soft 404), any journal OG returning `500`, or any `noindex` post appearing in `sitemap.xml` or the main feed.
10. **Day 7 journal review:** Compare baseline vs. Day 7 journal counts, list any small batches published or `noindex` adjustments approved, and decide the next controlled batch (use `Research/daily_monitoring_template.md`).

### Rule 42 — Reading Quality Gate by Engaged Time & Scroll Depth (v3.6.0 — Cross-Link `goploraa-growth-strategy-skill` #63–#64 Owner)
Single analytics threshold owner: **`../goploraa-growth-strategy-skill/references/audit_rules_and_thresholds.json#analytics_engagement_funnel`** (GA4 + Custom Neon zero-cost stack, **NO Microsoft Clarity**, zero duplicated thresholds):
1. **Sample Floor Before Editorial Verdict:** Never judge article quality from 1 click; require at least **`30` distinct sessions per `(lang, template)` group** (`it/journal`, `ja/journal`, `es/journal`, `en/journal`) before concluding reading quality (Rule 7 `>= 300` views / `>= 30` AI citations remains required before single-post headline strategy pivots).
2. **Median Over Average:** Evaluate **median engaged time** (`PERCENTILE_CONT(0.5)` from 15s visible-tab heartbeats) rather than mean so idle background tabs never distort quality verdicts.
3. **Good Reading Signals:** Median engaged time `> 60s`, scroll depth `> 50%`, Rule 39 itinerary box viewed (`rule39_view`), internal click to `/itinerary/*` or `/cost/*` (`internal_click`), or affiliate outbound click (`affiliate_click`).
4. **Bad Reading Signals (Trigger Editorial Review once `n >= 30`):** Exit `< 10s`, scroll `< 25%`, and zero second page / zero Rule 39 view — audit opening hook, verdict clarity, mobile above-the-fold layout, and query-entity match before writing more posts in that cluster.

### Rule 43 — Market Profile Briefing Check (v3.7.0 — Cross-Link `localization-skill` #82–#89 Registry Owner)
Single profile data owner: **`../localization-skill/references/languages_registry.json`** (zero duplicated thresholds; gate actions delegated to `ux-ui-skill` #121–#124, `seo-indexing-skill` #104–#107, and `goploraa-growth-strategy-skill` #65–#68):
1. **Browser & AI Answer Readiness:** Lead with a direct 40 to 60 word answer within the language's script cap, a dated local-currency cost table with methodology, exact entity names, official advisory source, and the Rule 39 decision layer (never a single-fact zero-click snippet).
2. **Social & Messaging Share Hook:** Craft a mobile-Safari-safe 2-second hook and verify OG share card readiness (`1280x720` JPG, localized title/description, zero dashes) for the market's primary `messaging_share` surface (`WhatsApp`, `LINE`, `KakaoTalk`, `Telegram`, `iMessage`) with clean UTM canonical discipline.
3. **Affiliate & Payment Reality:** Match the briefing's booking angle and cost currency strictly to the language's `affiliate_profile` and `payment_trust_profile` — non-advertorial tone, zero affiliate links above the answer/verdict block, and zero unverified local payment claims.
4. **Legal Disclosure Gate:** Require local-language affiliate disclosure before the first affiliate link plus market-specific regulator rules (mandatory Japan `[PR]` / `広告` stealth-marketing label on `ja`, German *Werbung* notice on `de`, Korean KFTC disclosure on `ko`).
5. **IndexNow Freshness Trigger:** Trigger `ping_indexnow.py --with-siblings` on every approved publish or update so Bing, Edge, DuckDuckGo, Ecosia, Qwant, and Yandex receive immediate freshness signals.

### Rule 44 — AI Overview Single-Fact Zero-Click Filter (v3.8.0)
Single-source rule: **`./references/daily_quota_rules.json#hard_guardrails.ai_overview_single_fact_zero_click_filter_rule_44`**:
1. **Flag 1-Sentence Lookup Candidates:** Flag any editorial candidate whose primary query is a single-sentence factual lookup (`when/where was X filmed`, `release date`, `opening hours`, `vart är X inspelad`) that Google AI Overviews answer fully in 2 lines (proven Dec 29 GSC: `0%–0.5%` CTR at positions `#1.0–#8.6` vs. `2.2%–20%` CTR on decision-angle posts).
2. **Kill or Pair With Click-Requiring Trip Decision:** Either **KILL** the candidate if no real travel decision exists, OR require `seoTitle` and the lead answer to pair the factual hook with a click-requiring travel decision (**route + real daily cost + alternatives** + Rule 39 itinerary box) that an AI Overview cannot replace in 2 lines.

## Stage-by-Stage Procedure

### Stage 1: Expiry Debt Gate + Engagement Loop + Scored Trend-First Scan
0. **Run Expiry Debt Gate FIRST (Rule 29):**
   ```powershell
   python F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\scripts\resolve_expiry_debt.py --journal-dir F:\BestPlaces\Goplora\frontend\content\journal
   ```
   If blocked (`> 30` posts expiring within 72h), run with `--apply` to refresh evergreen posts (`+90d`) and set `noindex: true` on ephemeral posts before writing new content.
1. Run `python F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\scripts\fetch_journal_performance.py`
   (only act on posts meeting Rule 7: >= 300 views/sessions AND >= 30 AI citations).
2. Audit coverage:
   `python F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\scripts\fetch_live_briefing_data.py --list-journal`
3. **Mandatory Trend-First Scan + 100-Point Editorial Filter (Rules 8, 26–32):**
   - **Step A (Run Trend-First Scanner across all 152 countries in strict Tier order):**
     ```powershell
     python F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\scripts\fetch_google_trends.py --all-tiers --top-per-geo 20 --pool-out F:\BestPlaces\Goplora\Research\trend_pool_latest.json
     ```
   - **Step B (Run 100-Point Editorial Scorer — Threshold >= 65/100, Ephemeral <= 20%):**
     ```powershell
     python F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\scripts\score_editorial_candidates.py --pool F:\BestPlaces\Goplora\Research\trend_pool_latest.json --ceiling 20 --out F:\BestPlaces\Goplora\Research\editorial_scored_latest.json
     ```
   - **Step C (Inspect Top SERP Winnability & Lock Approved Pool >= 65/100):**
     - Approve ONLY candidates scoring `>= 65/100` with `Travel Intent >= 15/30` and `Ephemeral <= 20%`.
     - Record `editorialScore`, `lifespanClass` (`evergreen | timely | ephemeral`), and `serpType` in frontmatter, and print both the Approved Table and Killed Trends Audit in the Approval Summary.
   - Reference [country_tiers.json](./references/country_tiers.json) and
     [localization.json](./references/localization.json).

### Stage 2: Two-Layer Grounded Data Pull
1. Fetch Goploraa live metrics:
   `python F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\scripts\fetch_live_briefing_data.py --slugs slug1,slug2 --months 1,2,3,4`
2. Verify breaking facts, dates, and official URLs via `search_web` against primary sources.

### Stage 3: Draft Localized Briefing(s) & 6-Pillar Categorization Rule
Every post gets **exactly 1 primary `pillar`** (never multi-categorize and dilute hub counts) plus optional `tags` (`["US", "en", "film-travel"]`):
1. `trending-now` (**Trending Now**): Direct Google Trends breakout posts (`christmas 2026`, `gurk`, `gabersdorf`, `el gordo`, viral town/event breakouts). **Validator requires frontmatter Trend Proof fields:** `trendPhrase`, `trendGeo`, `trendWindow` (`4h|24h|48h|7d`), `trendVolume`, `trendSource`, AND exact `trendPhrase` inside the `title` or first 100 words of the body.
2. `where-and-when` (**Where & When**): Best place, best time, seasonal, weather escapes (`storms christmas week`), supermoon, beaches (`beach California`), ski areas (`skigebiet`).
3. `real-budgets` (**Real Budgets**): Trip costs, currency shifts (`yen`), tourist taxes, flight pricing, daily/weekly math.
4. `head-to-head` (**Head-to-Head**): Two-place comparisons (`Morocco vs Egypt`, `Phu Quoc vs Da Nang`, `Tokyo vs Kyoto`).
5. `visa-and-logistics` (**Visa & Logistics**): Visas (`january visa bulletin`, `overseas citizenship of india`), MDAC, ETA, airports (`flughafen`), strikes, entry rules, health/safety alerts.
6. `culture-film-sport` (**Culture, Film & Sport**): Filming locations (`clint eastwood movies`), football matches (`al-ahli vs al-nassr`), F1, festivals, Christmas charity/market events (`weihnachten`, `ö3-weihnachtswunder`), TV show locations, celebrity town trends.

Follow [editorial_style_and_schema.md](./references/editorial_style_and_schema.md) and encode
local country specs from [localization.json](./references/localization.json) (currency format,
units, date format, origin airports, spelling, RTL, `reviewAfter`, `author`, `reviewer`,
`sensitiveTopic`, `ymylCategory`/`ymylDisclaimer`).

### Stage 4: Unified Pre-Publish Gate (Merged Rule 16 + 17 + Rule 41 UX/Media Gate)
Run ONE command for ONE pass/fail report across all posts, schemas, hreflang groups, internal
links, live API slugs, **Rule 41 `ux-ui-skill` single-source thresholds & media/card checks**,
and TypeScript:
```powershell
python F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\scripts\prepublish_gate.py
```

### Stage 5: 5 Final Deliverables + Human Approval Gate (Email & Chat Summary)
Never dump 20 raw Markdown files into chat. Save the dated summary to
`F:\BestPlaces\Goplora\Research\daily_approvals\<YYYY-MM-DD>_<morning|evening>.md`, present a crisp
summary table, and email the Approval Summary to `goplora2027@gmail.com` using:
```powershell
python F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\scripts\send_approval_email.py --to goplora2027@gmail.com --subject "Goploraa <Morning|Evening> Approval Summary (<YYYY-MM-DD>)" --markdown-file F:\BestPlaces\Goplora\Research\daily_approvals\<YYYY-MM-DD>_<morning|evening>.md
```

Every full daily run delivers these **5 outputs**:
1. **Approval Summary Table:** 1 row per post (`Rank | Approval Cluster (A/B/C/D) | Tier | Locale | Slug | Title (containing exact searched trend phrase) | Trend Proof (Geo | Window | Exact Phrase | Volume | Growth | Status | Source | Region) | Official Source | Live Cards | Validator Status`). Every single post MUST map to one exact trend phrase with full `Trend Proof` (zero policy filler). Wait for explicit user approval (`approve all`, `approve Cluster A and B`, `kill Cluster D`, `rewrite title 3`, or `publish now`) before merging to `main`.
2. **Published Posts:** Validated `.md` files in correct locale folders with reciprocal `translationGroup`, regional `hreflang`, localized OG card, and active sitemap inclusion.
3. **Distribution Pack per Pillar (4 total, not per translation):** 3 native-language Pinterest pins (with captions), 1 35-second YouTube Short script (hook in first 3s), and 1 Resend newsletter blurb with native subject line saved to `F:\BestPlaces\Goplora\Research\journal_distribution_spring_2027.md`.
4. **Verification Report + Wave Crawl Log:** `prepublish_gate.py` output, `npm run build` result, commit hash, IndexNow HTTP status per wave, submitted URLs, and automatic wave-vs-IndexNow-vs-first-crawl logging (`scripts/log_wave_crawl.py --summary`).
5. **Next Run Queue:** Posts approaching/past `reviewAfter`, any locales due next in the 3-day rotation, banked trends that passed Rule 10, and the 72-hour indexing rate check for the Rule 25 kill switch.

### Stage 6: Publish, Log Wave Crawl Velocity & Instant IndexNow Ping
After approval, commit, push to `origin main`, and run with `--with-siblings --wave <1|2|3|4>`
so updated `en` siblings are recrawled and Wave publish/IndexNow timing is logged automatically:
```powershell
python F:\BestPlaces\Goplora\.agents\skills\goploraa-journal-desk\scripts\ping_indexnow.py --with-siblings --wave 1 <urls...>
```

## Universal One-Line Start Command (Auto-Detects Morning vs. Evening)
- **Simple command:** `Run goploraa-journal-desk now`
  - **Auto-detects Africa/Dar_es_Salaam time automatically:**
    - **Morning (`05:00` to `15:59` EAT):** Runs the **Full 20-Post Morning Drop** (`12 Tier 1, 5 Tier 2, 3 Tier 3`), validates via `prepublish_gate.py`, pushes to `journal/<YYYY-MM-DD>-morning`, emails the Approval Summary to `goplora2027@gmail.com`, and never merges to `main` without approval.
    - **Evening (`16:00` to `04:59` EAT):** First audits today's morning/earlier batch trends for 10-to-12-hour relevance (`STILL SURGING / STEADY / FADED`), then drafts **20 fresh non-overlapping posts** (`12 Tier 1, 5 Tier 2, 3 Tier 3`), validates via `prepublish_gate.py`, pushes to `journal/<YYYY-MM-DD>-evening`, emails both the Relevance Audit and Approval Summary to `goplora2027@gmail.com`, and never merges to `main` without approval.
- **Explicit overrides:** `Run goploraa-journal-desk morning drop now` | `Run goploraa-journal-desk evening run now` | `Run journal desk, Spain trend only, es pillar first.` | `Run journal desk and publish now if validator passes.`
