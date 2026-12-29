---
name: seo-indexing-skill
description: >-
  Comprehensive 109-feature SEO indexing, canonical ownership, strict HTTP status code truth,
  backend failure classification, sitemap & robots protection, Open Graph survival, cost callback
  safety, schema truth, itinerary uniqueness, deployment smoke verification, 7-day Search Console
  monitoring (Features 91 to 100), localized bot/query/sitemap smoke gates (Features 101 to 103),
  Bing/IndexNow, local search engine (Naver/Yandex/Baidu-blocked), AI crawler/citation, and UTM
  canonical protection gates (Features 104 to 107), plus Internal Link Equity & Orphan Page-1
  Guard (#108) and GSC Validation Allowlist, Crawl Velocity & Recrawl-Proof Gate (#109) skill
  (v1.3.0). Cross-linked with localization-skill (v1.3.0), goploraa-growth-strategy-skill
  (v1.4.0), goploraa-journal-desk (v3.8.0), and ux-ui-skill (v1.7.0).
---

# SEO Indexing Skill (`seo-indexing-skill` — v1.3.0, 109 Features)

## Skill Identity

1. **Name:** `seo-indexing-skill` (v1.3.0)
2. **Purpose:** Prevent indexing, canonical, HTTP status, streaming soft 404, false 404, sitemap, schema, Open Graph, cost formatting, duplicate itinerary, and backend failure defects before publish and before deploy.
3. **Applies to:** Homepage (`/`), `/destinations`, `/destinations/[slug]`, `/itinerary`, `/itinerary/[slug]`, `/cost`, `/cost/[slug]`, `/attractions/[slug]`, `/things-to-do`, `/things-to-do/[dest]`, `/things-to-do/[dest]/[slug]`, `/journal`, `/journal/[slug]`, `/[country]/journal`, `/[country]/journal/[slug]`, `/from`, `/from/[origin]`, `/from/[origin]/[slug]`, `/near`, `/near/me`, `/near/[city]`, `/explore`, `/best-places`, `/best-places/[slug]`, `/compare`, `/compare/[slug]`, `/trip-cost-index`, `/authors/[slug]`, `/terms`, `/methodology`, `/about`, `/contact`, `/disclosure`, `/privacy`, `/sitemap`, `/sitemap.xml`, `/robots.txt`.
4. **Hard Rule:** **Local build pass is NOT live proof.** Live production status proof is mandatory after every deploy before clicking Search Console **Validate Fix**.
5. **Cross Links:**
   - **Journal Skill:** `../goploraa-journal-desk/SKILL.md` (Rule 41 UX/Media & Indexing Gate + Journal Indexing Monitoring 1 to 10)
   - **UX Skill:** `../ux-ui-skill/SKILL.md` (Features 111 to 115, Skeleton Status Rule, Error State Truth, Card Link Status, Absolute Zero Dash Rule)
   - **Single-Source Configs:** `./references/audit_rules_and_thresholds.json` (Monitoring & Indexing Owner) + `../ux-ui-skill/references/audit_rules_and_thresholds.json` (UX/Media Threshold Owner)

---

## Hard BLOCK Rules (Validator Auto-FAIL)

Any single failure below is an immediate **HARD FAIL / BLOCK** on publish or merge:

1. Homepage canonical (`/`) inherited by any child route.
2. Invalid slug returns HTTP `200` (soft 404) for either Googlebot or normal browser UA.
3. Valid page returns HTTP `404` or `noindex` during mocked transient backend failure (`503`, timeout, socket reset).
4. Sitemap is empty, non-200, or contains `noindex`, redirect, `http://`, `www.`, or non-canonical URLs.
5. Open Graph image route returns HTTP `500` or wrong `Content-Type` (including Arabic, Japanese, Chinese, symbol-heavy titles, or backend outage).
6. Cost sample renders capture group corruption (e.g. `comfort65/day` from `$1` interpolation).
7. Any itinerary contains duplicate day highlights or mismatched day count.
8. Dataset schema missing `license` URL or `/terms#data-license` anchor missing/mismatched.
9. Journal internal link returns non-200 or targets a `noindex` / invalid slug.
10. Schema URL (`author`, `reviewedBy`, `mentions`, `item`, `image`, `license`) returns non-200.
11. Deploy closes without a live status table and a Day 7 monitoring review plan.

---

## Complete 100-Feature Specification (Exact Numbering 1 to 100)

### Group 1. Canonical and URL Truth (Features 1 to 10)
1. **Root layout never sets homepage canonical:** `src/app/layout.tsx` defines `metadataBase` only; `alternates.canonical: "/"` lives exclusively on `src/app/page.tsx`.
2. **Every indexable route sets self referencing canonical:** Every static and dynamic `page.tsx` (or segment `layout.tsx` for client pages) explicitly sets its own self referencing canonical URL.
3. **Dynamic route canonical built from validated slug only:** Canonical uses the validated entity slug (after 404 check), never unvalidated raw params.
4. **Locale route canonical points to own locale URL:** `/es/journal/*`, `/ar/journal/*`, `/ja/journal/*`, etc. canonicalize to their own locale path, never to English.
5. **Hreflang set reciprocal and complete or omitted cleanly:** Every language alternate links back reciprocally with valid regional codes and `x-default`.
6. **Canonical URL uses HTTPS and preferred host and no trailing variant duplication:** Always `https://goploraa.com/...` (no `http://`, no `www.`, no duplicate trailing slash).
7. **Redirect target is final canonical URL in one hop:** `http://`, `www.`, and legacy paths 301-redirect in a single hop to `https://goploraa.com/...`.
8. **Internal links point to canonical URL directly, never redirect chain:** Navigation, cards, breadcrumbs, and prose link directly to final canonical paths.
9. **Pagination canonical points to own page where indexable, or clean rule documented:** Never silently canonicalize page 2+ to page 1 unless intentionally non-indexable.
10. **Query filter pages noindex or canonical to clean hub, never duplicate indexable copies:** Filter/search query combinations must never generate competing indexed duplicates.

### Group 2. Status Code Truth (Features 11 to 20)
11. **Valid page returns 200:** Every valid destination, itinerary, cost, attraction, journal, origin, near, and hub page returns strict HTTP `200`.
12. **Missing slug returns strict 404:** Nonexistent slugs return strict HTTP `404` status code (not `200`).
13. **Soft 404 banned. 200 with 404 content is BLOCK:** Any response returning HTTP `200` with "Not Found" content or `NEXT_HTTP_ERROR_FALLBACK;404` is a hard BLOCK.
14. **Temporary backend failure returns 503 or stale cached 200:** Upstream outage preserves ISR stale `200` cache or emits temporary `503`/error boundary.
15. **False 404 banned. Transient failure never becomes 404 or noindex:** Network resets, timeouts, `429`, and `5xx` must NEVER return `null` into `notFound()`.
16. **Root loading streaming banned where it masks slug status:** Root `src/app/loading.tsx` and dynamic-segment/ancestor `loading.tsx` files are banned when they flush HTTP `200` before `notFound()` resolves.
17. **Scoped skeleton allowed only where status already safe:** Keep `loading.tsx` only on leaf non-404 routes or isolated `(index)` route groups that cannot wrap dynamic `[slug]` children.
18. **Error page for temporary failure shows retry action:** `src/app/error.tsx` displays a clear temporary message and working retry button without claiming the page does not exist.
19. **Missing page shows useful next links and noindex meta:** `not-found.tsx` pairs strict HTTP `404` with `<meta name="robots" content="noindex">` and helpful recovery navigation.
20. **Invalid slug test required for every dynamic route type:** Test invalid slugs on destination, itinerary, cost, attraction, things to do, origin, origin corridor, near city, best places month, English journal, localized journal, and compare routes before deploy.

### Group 3. Backend and Reliability (Features 21 to 30)
21. **Backend 404 classified genuine missing:** HTTP `404` from Go API returns `null` in 1 attempt (0 retries) so Next.js calls `notFound()`.
22. **Backend 429 and 5xx classified transient:** HTTP `429`, `500`, `502`, `503`, `504`, `520` to `524` are classified transient and throw `UpstreamApiError` if retries exhaust.
23. **Timeout and socket reset classified transient:** `TypeError` (`UND_ERR_SOCKET`, `ECONNRESET`), `TimeoutError`, and `AbortError` are classified transient.
24. **Retry safe GET and HEAD only with bounded timeout and jitter backoff:** Max 3 attempts, bounded per-attempt timeout (`8s` initial, `10s` retries), jittered backoff (`300ms`, `900ms`).
25. **Never retry unsafe method blindly:** `POST`, `PUT`, `PATCH`, `DELETE` execute once with zero blind retries.
26. **Never send hop by hop headers:** Never add HTTP/2 or HTTP/3 prohibited headers such as `Connection: close`.
27. **ISR stale page preserved during regeneration failure:** Throwing `UpstreamApiError` during background ISR keeps serving the last good cached HTTP `200` response.
28. **Sitemap generation protected during backend outage:** Runtime `sitemap.ts` passes `throwOnError: true` so ISR preserves the last valid XML instead of writing an empty sitemap.
29. **OG generation protected during backend outage:** OG routes catch `UpstreamApiError` and render a valid branded fallback PNG with HTTP `200`.
30. **Runtime error rate measured per 1000 requests after deploy:** Track Vercel runtime fetch failures and OG errors per 1,000 requests against baseline (`891` fetch failures / `17+` OG 5xx in 7 days).

### Group 4. Sitemap and Robots (Features 31 to 40)
31. **Sitemap returns 200 and valid XML:** `/sitemap.xml` returns HTTP `200`, valid XML `<urlset>`, and `Content-Type: application/xml`.
32. **Sitemap never empty during outage:** Enforced URL count floor (healthy baseline `>= 700`, current `1,072`) with stale-cache protection.
33. **Sitemap includes only indexable canonical HTTPS URLs:** Every `<loc>` uses `https://goploraa.com/...` and resolves HTTP `200` with matching self canonical.
34. **Noindex URLs excluded from sitemap and html sitemap:** Both `sitemap.ts` and `sitemap/page.tsx` filter out `post.noindex` and `ephemeral` posts.
35. **Redirect URLs excluded from sitemap:** Never list redirecting aliases or legacy URLs in `sitemap.xml`.
36. **Duplicate host and protocol variants excluded:** Zero `http://` or `www.` URLs in `sitemap.xml`.
37. **Lastmod truthful, never fake fresh date on unchanged page:** Update `lastModified` / `updatedAt` only when content or data genuinely changes.
38. **Sitemap index splits cleanly when URL count grows:** Split into clean sitemap index files well before the 50,000 URL / 50 MB protocol limit.
39. **Robots file allows crawl of indexable routes and sitemap discovery:** `robots.ts` allows `/` (disallowing `/api/`) and declares `Sitemap: https://goploraa.com/sitemap.xml`.
40. **Robots block never used as substitute for noindex where removal needed:** Use `<meta name="robots" content="noindex">` (not `Disallow`) when removing indexed pages so Googlebot can recrawl and drop them.

### Group 5. Metadata and Discover (Features 41 to 50)
41. **Title unique, truthful, no dash rule pass:** Every page has a unique, answer-first `<title>` passing UX Feature #114 (zero em dash, en dash, or hyphen in visible copy).
42. **Meta description unique, verdict first, length controlled:** Concise verdict-first meta description (`<= 155` chars target for journal/itinerary).
43. **Robots meta max image preview large where Discover intended:** Emit `max-image-preview:large, max-snippet:-1` on indexed content pages.
44. **OG title and description match page truth:** Open Graph text matches the visible page verdict without clickbait discrepancy.
45. **OG image 1280 by 720 JPEG for Discover pages where required:** Discover journal/itinerary pages serve `1280x720` JPEG OG images via `/api/og-jpg` alongside WebP on-page heroes.
46. **OG route never returns 500, fallback image required:** Materialize `ImageResponse` buffer inside `try/catch` and return guaranteed-safe fallback PNG (`HTTP 200`) on any Satori font error.
47. **OG text sanitizes symbols and bidi and control characters:** Shared `src/lib/og.ts` `sanitizeOgText()` strips/replaces `≈`, `₪`, `₩`, `₹`, `฿`, `₫` and invisible bidi/control characters.
48. **Twitter card matches OG truth:** `summary_large_image` card mirrors verified title, description, and image URL.
49. **Author byline visible and author URL resolves 200:** Named author (`/authors/david-h`) and reviewer (`/authors/elena-r`) visible on page and resolving HTTP `200`.
50. **Hero image alt truthful, size declared, CLS zero:** Place-specific `alt >= 15` chars, explicit `width` and `height`, `16:9` aspect ratio, zero layout shift.

### Group 6. Schema Truth (Features 51 to 60)
51. **Article schema matches visible author, date, headline, image:** Every JSON-LD `Article` field matches visible DOM content.
52. **TouristTrip schema matches visible itinerary and cost:** Itinerary JSON-LD reflects exact visible route days and live API ground costs.
53. **FAQ schema matches visible questions and answers only:** Never emit hidden FAQ entries not rendered visibly on the page.
54. **Breadcrumb schema matches visible path and canonical URLs:** Every `BreadcrumbList` item URL is canonical HTTPS and resolves HTTP `200`.
55. **Dataset schema includes license URL and free access flag where true:** `buildCostIndexSchema()` emits `license: "https://goploraa.com/terms#data-license"` and `isAccessibleForFree: true`.
56. **License anchor exists on terms page and matches schema:** `/terms` renders `id="data-license"` documenting proprietary ownership, attribution, commercial restrictions, and third-party source ownership.
57. **ItemList schema URLs all resolve 200 and canonical:** Every `ItemList` entry points to an indexable canonical `200` URL.
58. **Person and ProfilePage schema for authors resolve 200:** Author profile schema URLs resolve HTTP `200` with matching bio and role.
59. **Schema never claims rating, price, or availability not visible on page:** Zero fabricated offers, ratings, or unrendered prices in JSON-LD.
60. **Schema URL audit required before publish and deploy:** Automated validator audits all JSON-LD URLs before publish and release.

### Group 7. Content Quality and Index Selection (Features 61 to 70)
61. **Thin duplicate post gets rewrite or noindex before publish:** Boilerplate trend posts without a unique verified answer must be rewritten or marked `noindex: true` prior to publish.
62. **Trend spin off needs unique answer, verified facts, real cost where promised:** Headlines promising filming dates, budgets, or logistics must answer that exact query directly in the first 100 words.
63. **Bulk publish and bulk rewrite and bulk noindex need batch plan:** Any multi-post structural change requires a documented batch plan and Search Console baseline.
64. **Zero impression pages never mass churned in one blast:** Avoid simultaneous mass title/copy churn across zero-impression pages.
65. **Cost rendering uses callback replacement, capture group bug banned:** `syncSummaryCosts()` uses callback functions `(_match, tail) => ...` so `$1` in `$165`, `$115`, etc. is never treated as capture group 1.
66. **Cost values come from live API or verified source, never invented:** Every daily budget matches Neon/Go API live values or cited official sources.
67. **Itinerary day highlights unique inside same itinerary:** Zero repeated `highlight` entries within any 3-day or 5-day itinerary across all 140 destinations.
68. **Itinerary day count matches slug and visible days:** `-3-days` renders 3 distinct days and `-5-days` renders 5 distinct days.
69. **Replacement itinerary content comes from same destination data only:** Any Day 4/Day 5 deduplication pulls strictly from that destination's own `attractions_and_experiences` or `neighborhoods` rows.
70. **Internal related links point only to indexable 200 pages:** Never link `noindex`, 404, or redirect URLs as related reading.

### Group 8. Journal and Locale Indexing (Features 71 to 80)
71. **Journal post canonical self referencing per locale:** Every EN and non-EN journal post canonicalizes to its own path (`/[lang]/journal/[slug]`).
72. **Noindex journal post excluded from feed, sitemap, related cards:** Excluded from `/sitemap.xml`, `/sitemap`, main `/journal` feed, and related reading cards.
73. **Archive label clear where noindex post shown in archive toggle:** Archive toggle clearly labels archived/expired/ephemeral posts.
74. **Rule 39 itinerary box links resolve 200 and canonical:** Both 3-day and 5-day Rule 39 itinerary links resolve HTTP `200` and match canonical URLs.
75. **Journal schema itinerary mention resolves 200:** `about` and `mentions` `TouristTrip` URLs in Article JSON-LD resolve HTTP `200`.
76. **Locale missing version handled cleanly, no false hreflang:** Only emit `hreflang` entries for locales that genuinely exist and resolve HTTP `200`.
77. **Translated title and excerpt pass no dash and length and truth rules:** Non-EN titles and excerpts follow Feature #114 no dash rule, SERP length limits, and factual accuracy.
78. **Featured feed balance caps enforced where Discover feed intended:** Max 30% `head-to-head`, max 20% sport, featured editorial score `>= 85`, evergreen only.
79. **Sport and storm and ephemeral posts reviewed for noindex before index push:** Short-lived storm alerts and match scores are reviewed for `noindex: true` and `lifespanClass: "ephemeral"`.
80. **Journal publish gate fails on thin similarity, broken link, broken schema URL:** Enforced in `goploraa-journal-desk` Rule 41 validator (`validate_journal_post.py`).

### Group 9. Deploy and Search Console (Features 81 to 90)
81. **Merge gate approval table before main push:** Show diff summary, test results, and gate table and obtain approval before merging/pushing to `main`.
82. **Database migration restore point noted before execution:** Record Neon branch / PITR restore timestamp (`history_retention_seconds`) or create backup branch before executing any SQL migration, even when instructed to implement all.
83. **Live smoke test after every production deploy:** Run `scripts/live_smoke_check.py` against `https://goploraa.com` on the exact deployed commit.
84. **Live table shows status, canonical, sitemap count, OG status, cost sample, itinerary sample:** Present complete verified production status table after every deploy.
85. **Invalid slug live test with Googlebot agent and normal agent:** Test nonexistent slugs across all dynamic route types using both `Googlebot/2.1` and normal browser User-Agents (strict HTTP `404` + `noindex`).
86. **Validate Fix clicked only after live proof:** Never click Search Console **Validate Fix** after local build only; require live production pass first.
87. **Baseline metrics recorded before fix, compared after 7 days:** Store pre-fix Search Console and Vercel runtime baselines (`891` fetch failures / `17+` OG 5xx) and compare at Day 7.
88. **Crawled not indexed treated as quality selection, never forced bulk index:** Improve template quality and internal linking steadily rather than forcing bulk indexing requests.
89. **Page with redirect and excluded by noindex left alone where intentional:** Never click Validate Fix on intentional `http`/`www` redirects or intentional `noindex` storm/boilerplate exclusions.
90. **Incident log saved with commit, deployment ID, root cause, prevention rule added:** Persist smoke output and incident summary with commit SHA and Vercel deployment ID.

### Group 10. 7-Day Indexing Monitoring — Owner System (Features 91 to 100)
91. **Daily monitoring for 7 days after critical indexing fix:** Run daily monitoring at the same time each day for Days 1 to 7 following any critical indexing remediation deploy.
92. **Daily counts tracked:** Record Search Console `Server error (5xx)`, `Soft 404`, `Alternate page with proper canonical`, `Dataset license` status, `Indexed` count, and `Crawled - currently not indexed` count.
93. **Daily runtime errors and errors per 1000 requests:** Pull Vercel runtime error counts and calculate errors per 1,000 requests vs baseline (`891` / 7d).
94. **Daily sitemap status and URL count stability check:** Verify `/sitemap.xml` returns HTTP `200` and URL count remains stable near baseline (`1,072`, unless planned publish).
95. **Daily sample valid 200 and invalid strict 404 check:** Verify sample valid pages return HTTP `200` + self canonical, and sample invalid slugs return strict HTTP `404` + `noindex`.
96. **Alarm thresholds (same-day action required):**
    - Any valid page returns HTTP `404` or `500` live
    - Any invalid slug returns HTTP `200` live (soft 404)
    - Any OG image route returns HTTP `500`
    - Sitemap is empty or URL count drops sharply without planned change
    - Runtime fetch failures rise persistently without retry recovery
97. **Normal movement rule:** Small daily fluctuations in `Indexed` count and slow movement in `Crawled - currently not indexed` are normal Google quality selection, NOT an alarm.
98. **Intentional noindex rise recorded as expected, not failure:** Rising `Excluded by 'noindex' tag` counts from intentionally excluded expired storm / 28 boilerplate posts are expected and healthy.
99. **Freeze rule during validation:** During active Search Console validation, enforce strict freeze: **NO bulk title change, NO bulk URL change, NO bulk canonical change, NO bulk noindex change, NO bulk rewrite.** Critical bug fix allowed with live smoke table; small high-quality journal batches allowed only with full Rule 41 gate.
100. **Day 7 review report (HARD GATE):** Deploy cannot close without a Day 7 review plan and Day 7 report comparing baseline vs. current counts, Search Console validation statuses, next action, and permanent prevention rule added.

### Group 11. Localized Indexing Smoke Gates — Cross-Link `localization-skill` (Features 101 to 103)
101. **Root `/` bot and `Accept-Language` no-redirect smoke gate:** Verify `https://goploraa.com/` returns strict HTTP `200` (zero `301`/`302`) under `Googlebot/2.1`, normal browser UA, and `Accept-Language: it` / `he` headers; root canonical stays pure English.
102. **Query-parameter locale state ban:** Hard BLOCK any indexable internal link, canonical, or sitemap entry containing `?currency=`, `?passport=`, `?origin=`, or `?auto=1` query parameters (4-axis preferences stay in functional cookies/sessionStorage only; cross-linked to `localization-skill` #19 & #57).
103. **Localized sitemap index, RTL/hreflang, and English-leak smoke gate:** Once any non-English Tier A pilot launches, verify XML Sitemap Index (`sitemap-<lang>.xml`), reciprocal `hreflang` ONLY across published `200` locales, `/he` server-rendered `dir="rtl"` + `lang="he"`, and zero untranslated English body text leaks (cross-linked to `localization-skill` #33, #51–#60).

### Group 12. Multi-Engine, AI Crawler & Campaign Parameter Gates (Features 104 to 107)
104. **Bing Webmaster sitemap & IndexNow gate:** No Wave 2 scale (`es`, `ja`, `de`, `fr`) without verified Bing Webmaster Tools ownership (`BingSiteAuth.xml` or `msvalidate.01`), per-language sitemap discovery in Bing, core template indexing beyond homepage, and live IndexNow key + submission proof (`goploraa2026indexnow8f4c9a1e3b7d.txt`). One Bing fix unlocks Edge desktop, DuckDuckGo, Ecosia, Qwant, and Yahoo search simultaneously.
105. **Local search engine gate (Naver, Yandex, Baidu blocked rule):** Korean wave (`ko`) HARD FAILS without Naver Webmaster Search Advisor + Naver Blog/Cafe ecosystem audit; Russia / Kazakhstan / Uzbekistan English audience gets a read-only Yandex Webmaster audit later (no Russian language wave yet); **Baidu is explicitly BLOCKED** (zero investment until Simplified Chinese legal/ICP/hosting/content proof exists; `zh` targets Traditional Chinese `zh-Hant` HK/TW only).
106. **AI crawler & citation gate:** Govern `robots.txt` AI crawler allow/block matrix explicitly (allow AI search crawlers `OAI-SearchBot`, `PerplexityBot`, `ClaudeBot`, `Bingbot`, `Googlebot`; evaluate training-only crawlers `GPTBot`, `Google-Extended`, `CCBot`, `Bytespider` separately), treat `/llms.txt` as an optional non-ranking experiment (not ranking proof), and enforce answer-first 40–60 word openings + dated currency cost tables + valid Schema + Rule 39 decision layer so AI Overviews cite Goploraa without zero-click cannibalization.
107. **UTM & affiliate campaign canonical protection:** Social UTM parameters (`utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`) and affiliate/referral query params MUST always canonicalize to clean parameter-free HTTPS URLs, never enter sitemaps, and outbound affiliate links MUST carry `rel="sponsored noopener noreferrer"`.

### Group 13. Internal Link Equity & GSC Validation Discipline (Features 108 to 109)
108. **Internal Link Equity & Orphan Page-1 Guard:** Run a monthly Search Console `Links` audit: flag any Page-1 striker (`#1–#15`) receiving `<= 2` internal links (e.g., `belize-3-days`, `jamaica-3-days`, `bolivia-3-days`, `/from/*`, `/trip-cost-index`), OR any non-converting footer/legal cluster absorbing `> 25%` of total internal links while `external_links == 0` (cross-linked to `ux-ui-skill` #125 Footer & Nav Link Equity Cap — zero duplicate thresholds).
109. **GSC Validation Allowlist, Crawl Velocity & Recrawl-Proof Gate:**
    - Lock strict GSC **Validate Fix** Allowlist: **CLICK** ONLY on `Server error (5xx)`, `Soft 404`, `Alternate page with proper canonical`, and `Schema / Dataset license`; **NEVER CLICK** on intentional `Excluded by 'noindex' tag`, intentional `Page with redirect`, `Crawled - currently not indexed`, or `Discovered - currently not indexed`.
    - Track daily crawl velocity alongside Vercel runtime errors per `1,000` requests to evaluate Render cold-start urgency with evidence.
    - Require verified post-fix title recrawl proof (GSC URL Inspection / live snippet) before triggering `goploraa-growth-strategy-skill` Kill Rule #59 so recrawl lag never causes false kills.

---

## Reference Manuals & Scripts

- [canonical_and_status_rules.md](./references/canonical_and_status_rules.md) — Features 1 to 30
- [sitemap_and_robots_rules.md](./references/sitemap_and_robots_rules.md) — Features 31 to 40
- [schema_and_og_rules.md](./references/schema_and_og_rules.md) — Features 41 to 70
- [deploy_smoke_and_monitoring.md](./references/deploy_smoke_and_monitoring.md) — Features 71 to 100, daily monitoring report template, and alarm thresholds
- [audit_rules_and_thresholds.json](./references/audit_rules_and_thresholds.json) — Machine-readable `v1.0.0` thresholds, hard-fail flags, monitoring owner config, and 1–100 validator coverage mapping
- [scripts/validate_seo_indexing.py](./scripts/validate_seo_indexing.py) — Automated static/config/cross-skill validator & feature coverage auditor
- [scripts/live_smoke_check.py](./scripts/live_smoke_check.py) — Permanent 66-check live production smoke + strict 404 verification runner
