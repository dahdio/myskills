# Goploraa Journal Desk Skill (`v3.8.0` — 44 Rules + Journal Indexing Monitoring)

The **Goploraa Journal Desk** is a multilingual editorial system designed to research travel trends, produce articles, validate their quality, enforce **Rule 41 UX/Media & SEO Indexing Gates**, **Rule 42 Reading Quality Gate**, **Rule 43 Market Profile Briefing Check** (backed by `localization-skill` v1.3.0), **Rule 44 AI Overview Single-Fact Zero-Click Filter**, follow **Journal Indexing Monitoring (1 to 10)** cross-linked to `seo-indexing-skill` (Features 91 to 100), prepare promotional content, and manage publication.

**Main skill:** [`SKILL.md`](./SKILL.md)

Its main goal is to turn real travel trends into useful, researched Goploraa articles that help people decide where to travel, when to travel, and how much to spend.

---

## 1. What the Skill Can Do

| Ability | Purpose |
| --- | --- |
| Trend research | Discover popular searches across countries |
| Travel research | Find relevant travel news and changes |
| Destination research | Retrieve Goploraa destination costs, weather, and visa data |
| Article planning | Select topics and assign categories |
| Article writing | Prepare structured travel briefings |
| Localization | Adapt articles for different languages and countries |
| Fact checking | Require supporting sources for important claims |
| Quality checks | Identify formatting, content, and metadata problems |
| SEO preparation | Prepare canonical URLs, language relationships, and structured data |
| Distribution | Prepare Pinterest, YouTube, and newsletter content |
| Approval | Produce a summary for human review |
| Publishing | Support publication after approval |
| Indexing notification | Notify participating search engines through IndexNow |
| Performance tracking | Review reader engagement and recorded search referrals |
| Content updates | Identify articles that need fresh information |

The skill describes a complete newsroom workflow. Some steps have dedicated scripts, while others require an editor or AI agent to research, write, review, and coordinate the work.

---

## 2. Where Everything Is Stored

The skill lives inside the repository:

```text
Goplora/
├── .agents/
│   ├── automations/
│   │   └── goploraa-journal-daily-wave1.json
│   └── skills/
│       └── goploraa-journal-desk/
│           ├── README.md
│           ├── SKILL.md
│           ├── references/
│           │   ├── country_tiers.json
│           │   ├── localization.json
│           │   ├── daily_quota_rules.json
│           │   ├── editorial_style_and_schema.md
│           │   └── real_world_research_sources.md
│           └── scripts/
│               ├── fetch_google_trends.py
│               ├── fetch_live_briefing_data.py
│               ├── fetch_journal_performance.py
│               ├── validate_journal_post.py
│               ├── prepublish_gate.py
│               ├── send_approval_email.py
│               ├── ping_indexnow.py
│               └── log_wave_crawl.py
├── frontend/
│   ├── content/journal/
│   └── src/
│       ├── app/journal/
│       ├── app/[country]/journal/
│       ├── components/journal/
│       └── lib/
├── backend/
│   └── internal/
│       ├── handlers/
│       └── repository/
└── Research/
    ├── daily_approvals/
    ├── journal_distribution_spring_2027.md
    └── journal_wave_crawl_log.jsonl
```

The skill instructions tell the agent what to do. The scripts perform specific tasks. The frontend displays articles, and the backend supports reader engagement features.

---

## 3. How the Complete Workflow Works

The skill describes **six stages**:

```text
1. Find trends and review past performance
                  ↓
2. Gather verified travel information
                  ↓
3. Write and localize articles
                  ↓
4. Validate articles
                  ↓
5. Prepare deliverables and request approval
                  ↓
6. Publish approved articles and track indexing
```

A full run is intended to produce up to 20 articles per scheduled batch. The skill also defines rules for reducing output when there are too few useful trends, too many outdated articles, or weak indexing results.

---

## 4. Stage 1: Research and Trend Selection

This is where the newsroom begins. The skill requires articles to originate from **real search trends** (Trend-First Selection).

### Step 1: Review Existing Article Performance

Script: [`scripts/fetch_journal_performance.py`](./scripts/fetch_journal_performance.py)

Available metrics include:
- Article views
- Average reading time
- Scroll completion
- Upvotes
- Reactions
- Comments
- Affiliate clicks
- Recorded AI referral or citation visits
- Leading recorded AI sources

#### Minimum Sample Rule (Rule 7)

Both thresholds are required before changing editorial strategy based on performance:

| Metric | Minimum |
| --- | ---: |
| Views or sessions | 300 |
| AI citations or recorded AI visits | 30 |

Example:

| Article | Views | AI visits | Meets rule |
| --- | ---: | ---: | --- |
| Vietnam costs | 850 | 45 | Yes |
| Japan visas | 420 | 12 | No |
| Bali weather | 90 | 36 | No |

### Step 2: Check Existing Articles

Script: [`scripts/fetch_live_briefing_data.py`](./scripts/fetch_live_briefing_data.py)

With `--list-journal`, it lists existing articles and counts them by category and language to prevent duplicates and track coverage gaps.

### Step 3: Scan Google Trends

Script: [`scripts/fetch_google_trends.py`](./scripts/fetch_google_trends.py)

The skill specifies four time windows:

| Window | What it helps identify |
| --- | --- |
| 4 hours | Very recent interest |
| 24 hours | Today's major searches |
| 48 hours | Trends continuing over two days |
| 7 days | Larger trends developing over a week |

The scan covers **152 configured countries** in strict tier order:

| Tier | Countries | Intended role |
| --- | ---: | --- |
| Tier 1 | 29 | Highest priority markets |
| Tier 2 | 51 | Secondary priority markets |
| Tier 3 | 72 | Additional growth markets (80%+ coverage) |

#### Recorded Trend Proof Fields

For every trend, the editorial process records:
- Exact search phrase
- Country (ISO-2 geo)
- Time window (`4h`, `24h`, `48h`, `7d`)
- Search volume
- Growth percentage
- Active or ended status
- Associated news source
- Region with high interest

Illustrative format:

```text
Country: Japan
Window: 24h
Search phrase: Kyoto tourist tax
Volume: 100K+
Status: Active
Source: Official tourism announcement
Region: Kyoto
```

#### Automated vs. Manual Scope

The script supports live Google Trends RSS (zero API key, 24h active board with polite throttling, 429 retry, and 15-minute local cache) plus optional SerpApi access for full 4-window (`4h`, `24h`, `48h`, `7d`) scanning. Without `SERPAPI_API_KEY`, the RSS mode covers the active 24h board and provides direct `trends.google.com/trending?geo=<CC>&hours=48` links for live multi-window inspection. An editor or agent still confirms whether every travel angle is accurate and useful.

---

## 5. How the Skill Decides Which Trends Deserve Articles (3-Point Filter)

1. **Decision Impact:** Does the topic change where, when, or how much someone spends on a trip (e.g., entry fees, storms, new routes, major events)? Pure non-travel noise (`supreme court`, `stock market`, `dividend`, `irs refund`, `fahndung`, `goldpreis`, `nato`, `schulden`) is killed with a reason.
2. **Goploraa Connection:** Connects cleanly to at least two live Goploraa destination cards or planning tools (`/trip-cost-index`, `/compare`, `/cost/[slug]`, `/best-places/[month]`).
3. **Official Verification:** Key claims are checked against primary sources (immigration portals, tourism boards, public health authorities, airline announcements, official organizers).

The skill strictly bans filling daily quota with weak generic articles simply to hit 20.

---

## 6. Global Trend Expansion (Rule 9)

When one subject surges across multiple countries, the skill treats it as **one global trend family** rather than separate duplicate country posts.

### Detection Triggers (Any One)
- Same normalized entity or phrase is `Active` in **3 or more Tier 1 countries**, OR
- Combined search volume across geos exceeds **500,000 (`500K+`)**, OR
- Ranked **#1 in any Tier 1 country at >= 100,000 (`100K+`)**.

### Expansion Limits & Distinct Angles
- **Max 5 localized posts per global trend per drop** (and **max 10 per day** across Morning + Evening).
- All windows (`4h`, `24h`, `48h`, `7d`) and geos merge into **one combined Trend Proof block**.
- Every localized version must have a **different origin, language, currency, departure airports, live cards, and travel angle** (zero duplicate translations).
- Remaining Active geos/languages roll forward to the next run.

Example (film-related global trend):

| Audience | Distinct travel angle |
| --- | --- |
| United States (`en`) | Public filming locations in California (USD) |
| Austria & Germany (`de`) | Hohenwerfen Castle near Salzburg (EUR) |
| Spain (`es`) | Tabernas Desert & Sad Hill Cemetery (EUR) |
| France (`fr`) | European filming routes from Paris (EUR/CHF) |
| Italy (`it`) | Sergio Leone & Cinecitta in Rome + Almeria add-on (EUR) |

Death and disaster global trends also require primary-source verification (family spokesperson, BBC, Reuters, AP, or official statement; never TikTok), calm respectful headlines, zero affiliate links above the verdict, strictly public places (never private homes, ranches, or funerals), and `reviewAfter` within **72 hours**.

---

## 7. Daily Publishing Schedule

Configured timezone: `Africa/Dar_es_Salaam` (backup configuration in [`.agents/automations/goploraa-journal-daily-wave1.json`](../../automations/goploraa-journal-daily-wave1.json)).

| Batch | Dar es Salaam time | UTC | Target | Review branch |
| --- | --- | --- | ---: | --- |
| Morning | 8:00 AM | 5:00 AM | 20 posts | `journal/YYYY-MM-DD-morning` |
| Evening | 8:00 PM | 5:00 PM | 20 posts | `journal/YYYY-MM-DD-evening` |

### Morning Batch
1. Scan trends in strict Tier 1 -> Tier 2 -> Tier 3 order.
2. Rank relevant candidates and apply Global Trend Expansion.
3. Select up to 20 posts (`12 Tier 1, 5 Tier 2, 3 Tier 3`).
4. Research verified Goploraa data and primary sources.
5. Write localized articles and run `prepublish_gate.py`.
6. Save the Approval Summary to `Research/daily_approvals/YYYY-MM-DD_morning.md`.
7. Push ONLY to `journal/YYYY-MM-DD-morning` (never directly to `main`) and email the summary for human approval.

### Evening Batch
Starts with a **10-to-12-hour Relevance Audit** of the morning topics:

| Status | Meaning |
| --- | --- |
| Still Surging | Interest remains strong |
| Steady | Interest continues at a similar level |
| Faded | Interest declined and the topic may need an update |

Then selects up to 20 fresh non-overlapping posts, validates, pushes to `journal/YYYY-MM-DD-evening`, and emails both the audit and approval summary.

---

## 8. The 20-Post Allocation & Hard Guardrails

| Tier | Posts | Share |
| --- | ---: | ---: |
| Tier 1 | 12 | 60% |
| Tier 2 | 5 | 25% |
| Tier 3 | 3 | 15% |
| **Total per drop** | **20** | **100%** |

Batch guardrails:
- At least 7 posts written natively in their target language.
- At least 14 posts include a live destination card in local currency.
- At least 4 distinct origin languages represented.
- Max 3 posts per locale per drop; max 5 posts per translation group per drop.
- Do not start new clusters if more than 30 articles are past `reviewAfter`.
- Reduce output if 72-hour indexing rate drops below 70% (`15` posts) or 50% (`10` posts) for 3 straight days.
- Never invent weak filler articles simply to hit quota.

---

## 9. Post-Selection Approval Clusters

After selection and ranking, the 20 posts are grouped into four review clusters (by rank, not pre-invented themes):

| Cluster | Article ranks | Count |
| --- | --- | ---: |
| Cluster A | 1 to 5 | 5 |
| Cluster B | 6 to 10 | 5 |
| Cluster C | 11 to 15 | 5 |
| Cluster D | 16 to 20 | 5 |

This lets the owner approve selectively (`approve Cluster A and B`, `kill Cluster D`, `rewrite title 3`, or `approve all`).

---

## 10. Stage 2: Collect Verified Travel Data

Script: [`scripts/fetch_live_briefing_data.py`](./scripts/fetch_live_briefing_data.py)

Retrieves live verified data from Goploraa's API:
- **Destination details:** Name, country, region, recommended trip length, safety & family scores, best months, verified `images.goploraa.com` WebP hero image URL.
- **Costs:** Daily budget by spending tier and calculated 7-day ground totals (`Daily budget x 7 days`, clearly noting flights excluded).
- **Monthly weather:** Verdict (`Best / Okay / Avoid`), avg high/low temperatures, rainfall mm, crowd score, price multiplier.
- **Origin profiles:** Visa type, visa fee, estimated flight hours, flight price range, official visa portal URL.

External primary sources (governments, tourism boards, health agencies, airlines) remain mandatory for fast-changing claims.

---

## 11. Stage 3: Article Writing & 6 Categories (Pillars)

Each article receives **exactly 1 primary `pillar`** plus optional `tags`:

| Pillar Slug | Display Name | Purpose |
| --- | --- | --- |
| `trending-now` | Trending Now | Direct Google Trends breakouts (requires frontmatter Trend Proof) |
| `where-and-when` | Where & When | Best places, seasonal timing, weather escapes, beaches, ski areas |
| `real-budgets` | Real Budgets | Daily/weekly trip math, currency shifts, tourist taxes, flight budgets |
| `head-to-head` | Head-to-Head | Two-destination comparisons (weather, crowds, beaches, exact costs) |
| `visa-and-logistics` | Visa & Logistics | Visas, MDAC/ETA, airports, strikes, entry rules, safety advisories |
| `culture-film-sport` | Culture, Film & Sport | Public filming locations, matches, F1, festivals, cultural events |

---

## 12. Headline Writing

Standard headlines follow **Hook + Curiosity Gap + Payoff** (e.g., *"Seven Days in Vietnam vs. Japan: How Much Will Each Trip Cost?"*).

Sensitive topics (death, outbreaks, disasters, crime) use calm, factual headlines with zero hype words and zero promotional cliches.

---

## 13. Article Structure & Live Destination Cards

Articles are Markdown files with YAML frontmatter plus structured sections (quick verdict, comparison table, weather/visa context, practical recommendations, official sources, FAQ, named author/reviewer, corrections).

Inline live card markers:
```markdown
::destination[vietnam]
::destinations[vietnam,sri-lanka]
```
The frontend renders live Goploraa cards for these slugs; prose figures still require periodic review via `reviewAfter`.

---

## 14. Article Metadata

Required frontmatter fields checked by the validator:

| Field | Purpose |
| --- | --- |
| `slug` | URL identifier (matches filename) |
| `title` | Main headline |
| `subtitle` | Secondary summary |
| `excerpt` | Meta description |
| `pillar` | One of the 6 primary categories |
| `publishedAt` | Publication date (`YYYY-MM-DD`) |
| `updatedAt` | Last verified date (`YYYY-MM-DD`) |
| `reviewAfter` | Freshness review date (`YYYY-MM-DD`) |
| `author` | Named human author |
| `reviewer` | Named human reviewer |
| `heroImage` | Verified WebP image URL |
| `heroAlt` | Descriptive alt text (>= 15 chars, localized) |
| `verdictSummary` | 60-second verdict summary |
| `verdictBullets` | Key bullet takeaways |
| `relatedDestinations` | Valid Goploraa destination slugs |
| `faq` | Structured Q&A pairs |

Additional fields support `lang`, `translationGroup`, `trendPhrase`, `trendGeo`, `trendWindow`, `trendVolume`, `trendSource`, `tags`, `sensitiveTopic`, `ymylCategory`, `ymylDisclaimer`, `claimDeadline`, `sources`, `corrections`, `affiliateDestination`, and `noindex`. See [`references/editorial_style_and_schema.md`](./references/editorial_style_and_schema.md).

---

## 15. Localization (17 Live Language Packs)

| Language | Code | Language | Code | Language | Code |
| --- | --- | --- | --- | --- | --- |
| English | `en` | Dutch | `nl` | Danish | `da` |
| Spanish | `es` | Japanese | `ja` | Finnish | `fi` |
| German | `de` | Korean | `ko` | Norwegian | `no` |
| French | `fr` | Traditional Chinese | `zh` | Swedish | `sv` |
| Italian | `it` | Arabic (RTL) | `ar` | Icelandic | `is` |
| Portuguese | `pt` | Hebrew (RTL) | `he` | | |

Localization covers local spelling (US `vacation`/`USD`/`miles`/`F` vs. UK `holiday`/`GBP`/`km`/`C`), currencies (`CHF` for Switzerland, `EUR` with local formatting, `JPY`, `KRW`, `HKD`, `ILS`, `AED`/`SAR`), departure airports, native search phrasing, RTL isolation for `ar`/`he`, and zero Simplified Chinese leaks in `zh-Hant-HK`. Frontend configuration lives in [`frontend/src/lib/journal-locales.ts`](../../../frontend/src/lib/journal-locales.ts).

---

## 16. Language Rollout Waves

- **Wave 1:** `en, es, de, fr, it, pt, nl`
- **Wave 2:** `ja, ko, zh, ar, he`
- **Wave 3:** `da, fi, no, sv, is`

All 17 language hubs are live and indexed, rotated across a 3-day Tier 1 schedule so no locale starves or floods.

---

## 17. Sensitive Topics (Rule 19)

Applies to death, disasters, disease outbreaks, crime, and safety alerts:
1. Calm, factual tone; zero hype wording.
2. Primary source verification (family spokesperson, BBC, Reuters, AP, or official authority; never TikTok).
3. Private homes, ranches, funerals, and family details are never travel content.
4. Affiliate links strictly below helpful advice, sources, and FAQ.
5. Short `reviewAfter` (within 72 hours for death/disaster global trends; 7 days for health outbreaks).

---

## 18. Regulated and High-Impact Topics (YMYL, Rule 20)

Configured categories: `health`, `visa`, `lottery`, `finance`, `safety`. Requires official `sources`, `updatedAt`, plain-language `ymylDisclaimer`, and `claimDeadline` where relevant (plus official SELAE reference and 18+ responsible play wording for lottery guides).

---

## 19. Freshness and Article Expiry (Rule 21)

| Article type | Intended `reviewAfter` |
| --- | --- |
| Sensitive death/disaster global trend | Within 72 hours |
| Health outbreak / urgent alert | 7 days |
| Fixed deadline event (e.g., El Gordo) | Official deadline date |
| Cost / seasonal guide | 90 days |

Overdue posts generate warnings by default or hard failures with `--strict-expiry`, and can be refreshed or set to `noindex: true`.

---

## 20. Stage 4: Validation

- **Individual & Cross-File Validator:** [`scripts/validate_journal_post.py`](./scripts/validate_journal_post.py) checks required fields, 6 valid pillars, Trend Proof fields + exact `trendPhrase` presence, zero em-dashes, zero escaped `\$`, multilingual banned cliches, named author/reviewer, Sensitive & YMYL gates, `heroAlt` and heading hierarchy, descriptive links, live Goploraa slugs, broken internal links, RTL safety, Simplified Chinese leak checks, FAQ completeness, freshness cap, and reciprocal `hreflang` across `translationGroup` sets.
- **Unified Pre-Publish Gate:** [`scripts/prepublish_gate.py`](./scripts/prepublish_gate.py) runs config integrity + full Markdown audit + `npx tsc --noEmit` in a single PASS/FAIL command.

A validator pass verifies structure and technical rules; human review remains essential for factual accuracy and editorial judgment.

---

## 21. SEO and Search Visibility

Every article ships with clean canonical URLs (`/journal/<slug>` or `/<lang>/journal/<slug>`), reciprocal regional `hreflang` (`en-US/CA/AU/NZ/GB/IE/SG/HK`, `de-DE/AT/CH/LU`, `fr-FR/BE/LU/CH/CA`, `zh-Hant-HK`, `ar-AE/SA/QA`, `he-IL`, `x-default`), Open Graph locale cards, `Article` + `FAQPage` + `BreadcrumbList` JSON-LD, sitemap inclusion, and native Markdown (`Accept: text/markdown`) + `/llms.txt` visibility.

---

## 22. Stage 5: Five Deliverables

1. **Approval Summary (`Research/daily_approvals/YYYY-MM-DD_<morning|evening>.md`):** Full ranked table (`Rank | Cluster | Tier | Locale | Slug | Title | Trend Proof | Official Source | Live Cards | Validator Status`) plus 1-click GitHub PR link.
2. **Article Files (`frontend/content/journal/`):** Validated localized Markdown files.
3. **Distribution Pack (`Research/journal_distribution_spring_2027.md`):** 3 native Pinterest pins with captions, 1 35-second YouTube Short script, and 1 newsletter blurb per pillar.
4. **Verification Report:** `prepublish_gate.py`, build output, commit hash, and IndexNow / crawl logs.
5. **Next-Run Queue:** Upcoming `reviewAfter` expirations, rollover Active trends, next locales in rotation, and 72-hour indexing kill-switch status.

---

## 23. Stage 6: Publishing and IndexNow

After human approval:
1. Merge approved review branch to `main` and push.
2. Verify live deployment URLs.
3. Run [`scripts/ping_indexnow.py`](./scripts/ping_indexnow.py) with `--with-siblings` so paired English and localized siblings are recrawled together.
4. Log publication, IndexNow response, and crawl observations via [`scripts/log_wave_crawl.py`](./scripts/log_wave_crawl.py).

---

## 24. Indexing Performance and Output Limits

| Recorded 72h indexing rate (3 straight days) | Intended drop limit |
| --- | ---: |
| 70% or higher | 20 posts |
| Below 70% | 15 posts |
| Below 50% | 10 posts |

`log_wave_crawl.py` records URL, locale, wave, publish time, IndexNow time/status, and supplied crawl/indexing observations; crawl outcomes must be fed from Search Console / Bing Webmaster telemetry.

---

## 25. Summary of the 25 Permanent Rules

| Rule | Meaning |
| --- | --- |
| 1 | Human approval required before merging new articles to `main` (unless explicitly authorized). |
| 2 | Zero em-dashes and zero escaped `\$` in article files. |
| 3 | Zero banned AI promotional cliches across supported languages. |
| 4 | Grounded live Goploraa API metrics and primary official sources. |
| 5 | Live embedded `::destination[]` cards. |
| 6 | Hook + Curiosity Gap + Payoff headlines (calm factual tone for sensitive topics). |
| 7 | Minimum sample (`>= 300` views AND `>= 30` AI citations) before changing strategy. |
| 8 | Trend-First Selection across Tier 1 (29) -> Tier 2 (51) -> Tier 3 (72), 4 timeframes, 20-min stop rule. |
| 9 | Global Trend Expansion (max 5 localized distinct-angle posts/drop, max 10/day, merged Trend Proof) + post-selection Ranking Clusters A-D. |
| 10 | 3-Point Goploraa Filter: Decision Impact, Goploraa Tie-In, Official Verification. |
| 11 | True localization (currency, spelling, units, airports, RTL, Traditional Chinese), never raw translation. |
| 12 | Clean localized paths and phased rollout waves. |
| 13 | Structured GEO signals: 60-second verdict, tables, `updatedAt`, official sources, FAQ JSON-LD. |
| 14 | Visible affiliate disclosure; no affiliate strips above verdict on sensitive posts. |
| 15 | Full-stack distribution packs (Pinterest, YouTube Shorts, Resend newsletter). |
| 16 | Unified single-command pre-publish gate (`prepublish_gate.py`, absorbing old Rule 17). |
| 17 | Merged into Rule 16. |
| 18 | Instant post-publish IndexNow sibling distribution. |
| 19 | Sensitive Topic Tone Gate (death, outbreaks, disasters, crime; public places only; 72h review for global death/disaster). |
| 20 | YMYL & Regulated Topic Gate (`health`, `visa`, `lottery`, `finance`, `safety`). |
| 21 | Freshness expiry (`reviewAfter`) and 30-post expired freshness cap. |
| 22 | Named human `author`, `reviewer`, and `corrections` accountability. |
| 23 | Accessibility & media checks (`heroAlt`, descriptive links, heading order, RTL safety). |
| 24 | Canonical, reciprocal regional `hreflang`, FAQ schema, and OG locale validation. |
| 25 | Twice-daily full 20-post cadence (`08:00` AM & `08:00` PM EAT), 12/5/3 tier split, anti-filler rule, and 72h indexing kill switch. |

---

## 26. Eight Research Channels

1. Google Trends Trending Now & Pinterest Trends
2. Airline route, schedule, and strike announcements
3. Currency and purchasing-power shifts (Frankfurter ECB FX)
4. Film, culture, festivals, and major sports events
5. Official government visa, border, and tourist-tax rules
6. Public health and severe weather authorities
7. Verified travel cost & hotel inflation indexes
8. Traveler discussions (used strictly for question discovery; claims verified against primary sources)

---

## 27. Script Reference & Common Commands

| Script | Main Function |
| --- | --- |
| [`fetch_google_trends.py`](./scripts/fetch_google_trends.py) | Trend-First 152-country scanner + Global Trend Expansion (`--test-global-expansion`) |
| [`fetch_live_briefing_data.py`](./scripts/fetch_live_briefing_data.py) | Fetch live Goploraa destination metrics and audit existing Journal files |
| [`fetch_journal_performance.py`](./scripts/fetch_journal_performance.py) | Read recorded Journal engagement & AI citation insights |
| [`validate_journal_post.py`](./scripts/validate_journal_post.py) | Automated multilingual Markdown & cross-file `hreflang` validator |
| [`prepublish_gate.py`](./scripts/prepublish_gate.py) | Unified single-command config + Markdown + TypeScript gate |
| [`send_approval_email.py`](./scripts/send_approval_email.py) | Email dated Approval Summaries via Resend |
| [`ping_indexnow.py`](./scripts/ping_indexnow.py) | Submit published URLs + translation siblings to IndexNow |
| [`log_wave_crawl.py`](./scripts/log_wave_crawl.py) | Log publish/IndexNow/crawl velocity and summarize 72h indexing rate |

```powershell
# List existing Journal briefings by locale & pillar
python .agents/skills/goploraa-journal-desk/scripts/fetch_live_briefing_data.py --list-journal

# Run Trend-First + Global Expansion scan across all 29 Tier 1 countries
python .agents/skills/goploraa-journal-desk/scripts/fetch_google_trends.py --tier 1 --top-per-geo 20

# Run Clint Eastwood Global Trend Expansion reference test
python .agents/skills/goploraa-journal-desk/scripts/fetch_google_trends.py --test-global-expansion

# Fetch live Goploraa metrics for specific destinations
python .agents/skills/goploraa-journal-desk/scripts/fetch_live_briefing_data.py --slugs vietnam,sri-lanka --months 1,2,3

# Review recorded engagement insights
python .agents/skills/goploraa-journal-desk/scripts/fetch_journal_performance.py

# Run unified pre-publish gate (add --strict-expiry to fail expired posts)
python .agents/skills/goploraa-journal-desk/scripts/prepublish_gate.py

# View wave crawl summary
python .agents/skills/goploraa-journal-desk/scripts/log_wave_crawl.py --summary
```

---

## 28. Frontend & Engagement Architecture

- **Markdown Loader & Types:** [`frontend/src/lib/journal.ts`](../../../frontend/src/lib/journal.ts), [`frontend/src/lib/journal-meta.ts`](../../../frontend/src/lib/journal-meta.ts), [`frontend/src/lib/journal-locales.ts`](../../../frontend/src/lib/journal-locales.ts)
- **Journal Routes:** [`frontend/src/app/journal/page.tsx`](../../../frontend/src/app/journal/page.tsx), [`frontend/src/app/journal/[slug]/page.tsx`](../../../frontend/src/app/journal/[slug]/page.tsx), and localized `/[country]/journal` routes
- **Engagement & Affiliate UI:** [`JournalEngagementPanel.tsx`](../../../frontend/src/components/journal/JournalEngagementPanel.tsx), [`JournalAffiliateStrip.tsx`](../../../frontend/src/components/journal/JournalAffiliateStrip.tsx)
- **Backend Engagement Storage:** [`backend/internal/handlers/journal.go`](../../../backend/internal/handlers/journal.go), [`backend/internal/repository/journal_engagement.go`](../../../backend/internal/repository/journal_engagement.go)

---

## 29. Natural-Language Commands

```text
Run goploraa-journal-desk now
Run goploraa-journal-desk morning drop now
Run goploraa-journal-desk evening run now
Run journal desk, Spain trend only, es pillar first.
Run journal desk and publish now if validator passes.
```

`Run goploraa-journal-desk now` automatically detects `Africa/Dar_es_Salaam` time (Morning `05:00-15:59` = 20-post Morning Drop; Evening `16:00-04:59` = Morning Relevance Audit + 20 fresh Evening posts), pushes only to a dated review branch, emails the approval summary, and waits for human approval before merging to `main`.

---

## 30. Known Operational Notes & Limitations

- **RSS vs. 4-Window SerpApi:** Without `SERPAPI_API_KEY`, `fetch_google_trends.py` uses official live Google Trends RSS (24h active board) and emits direct `trends.google.com/trending?geo=<CC>&hours=48` links for live multi-window checks.
- **Editorial Judgment Still Required:** Automated scripts validate structure, links, slugs, `hreflang`, Trend Proof presence, and formatting, while factual verification, native phrasing, and final merge approval remain human-gated.
- **Windows Path Defaults:** Several scripts default to `F:\BestPlaces\Goplora`; moving the repository to another machine or OS requires updating those path constants or using environment/relative path overrides.
- **Indexing Telemetry:** `log_wave_crawl.py` summarizes recorded crawl/indexing outcomes supplied from Search Console / Bing Webmaster tools; IndexNow `200` confirms receipt, not guaranteed ranking.

---

## Key Reference Files

| File | Purpose |
| --- | --- |
| [`SKILL.md`](./SKILL.md) | Complete 25-rule agent instructions |
| [`references/editorial_style_and_schema.md`](./references/editorial_style_and_schema.md) | Article YAML schema and editorial style |
| [`references/daily_quota_rules.json`](./references/daily_quota_rules.json) | Machine-readable quotas, Global Trend Expansion & 6 pillars |
| [`references/country_tiers.json`](./references/country_tiers.json) | 152 Tier 1 / 2 / 3 country priority lists |
| [`references/localization.json`](./references/localization.json) | 152-country currency, spelling, airport & locale specs |
| [`references/real_world_research_sources.md`](./references/real_world_research_sources.md) | 8 real-world research channels |
| [`Research/journal_distribution_spring_2027.md`](../../../Research/journal_distribution_spring_2027.md) | Pinterest, YouTube Shorts & newsletter distribution packs |
