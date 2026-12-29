---
name: localization-skill
description: >-
  90-feature platform localization skill for Goploraa (v1.3.0). Owns the 17-to-200 language
  registry (Tier A/B/C/D readiness separate from market wave order), Hybrid Detection Model
  (browser language + IP country dual-signal with zero forced server redirects, dismiss session-only,
  explicit-choice permanent cookie, 4-axis language/country/currency/passport separation, zero-IP-log
  Edge geo endpoint), translation pipeline & glossary, native quality gate, variant lock rules,
  script-aware SERP length caps, Neon/Go API translation contracts, SEO/UX localization rules,
  per-language market readiness & promotion/demotion gates, per-language median engagement
  comparison (#81), 7 verified per-language market ecosystem profiles with completeness validation
  (#82–#89), and Cross-Language Query-on-English Priority Queue (#90). Cross-links
  seo-indexing-skill (v1.3.0), ux-ui-skill (v1.7.0), goploraa-growth-strategy-skill (v1.4.0), and
  goploraa-journal-desk (v3.8.0) with zero duplicate thresholds.
---

# Goploraa Localization Skill (`localization-skill` — v1.3.0, 90 Features)

## Skill Identity & 5-Skill Ownership Boundary

1. **Name:** `localization-skill` (`v1.3.0`)
2. **Total Features:** **90** (exact numbered specification 1 to 90 across 9 groups)
3. **Purpose:** Operate Goploraa's multi-language system as a scalable **platform** (17 live Journal languages scaling selectively toward 200) with strict readiness tiers, zero English leaks, zero forced SEO redirects, zero unreviewed machine-translation dumps, median-first per-language engagement benchmarking, verified per-language market ecosystem profiles (browser, search, AI, social, affiliate, payment trust, legal/privacy), and GSC-driven cross-language translation prioritization.
4. **Non-Overlapping 5-Skill Boundary (Zero Duplicate Thresholds):**
   - **`localization-skill` (`v1.3.0`, 90 features):** Language registry (`languages_registry.json`), Tier A/B/C/D readiness, Hybrid Detection & 4-axis preference rules, translation pipeline/glossary, quality gate, variant lock, script title/meta caps, DB/API translation contract, localized affiliate parameters, market readiness & promotion/demotion gates, per-language median engagement comparison (#81), **7 verified market ecosystem profiles + completeness validator (#82–#89)**, and **Cross-Language Query-on-English Priority Queue (#90)**.
   - **`goploraa-growth-strategy-skill` (`v1.4.0`, 70 features):** Growth strategy truth, SWOT/TOWS, entity CTR, KPI realism, stop rules, market wave rollout order (#61), new language demand proof gate (#62), single-source analytics funnel & 30-session sample floor (#63–#64), browser/search weighted reach, AI/social referral KPIs, affiliate RPM/kill rules, consent sample-bias KPIs (#65–#68), **single-day traffic cliff triage (#69)**, and **same query-page device parity + non-owner CTR audit (#70)**.
   - **`seo-indexing-skill` (`v1.3.0`, 109 features):** Technical indexing truth, strict HTTP 404, 7-day Freeze & Monitoring (91–100), localized live smoke indexing proof (#101–#103), Bing/IndexNow, local search engines, AI crawler/citation, UTM canonical gates (#104–#107), **internal link equity & orphan Page-1 guard (#108)**, and **GSC Validation Allowlist / crawl velocity / recrawl-proof gate (#109)**.
   - **`ux-ui-skill` (`v1.7.0`, 125 features):** Interface truth, tokens, media, zero-dash #114, UX monitoring #115, floating locale UI / 4-axis selector / RTL & text-expansion interface specs (#116–#118), event placement & country-aware consent-safe tracking (#119–#120), secondary browser rendering, local-language equal-reject consent, affiliate trust/no-fake-badge, messaging OG share gates (#121–#124), and **Footer/Nav Link Equity Cap (#125)**.
   - **`goploraa-journal-desk` (`v3.8.0`, 44 rules):** Editorial research, Rule 39 itinerary boxes, Rule 41 editorial quality & indexing gate, Rule 42 reading quality gate, Rule 43 market profile briefing check, and **Rule 44 AI Overview Single-Fact Zero-Click Filter**.
5. **Core Separation Principle:**
   - **Registry Tier (`Base / Tier A / Tier B / Tier C / Tier D`) = Readiness & Publishing Surface.**
   - **Wave Order (`Wave 1..5`) = Locked Market Rollout Sequence (owned by `goploraa-growth-strategy-skill`).**
   - Never merge readiness tier with wave order, and never claim a language is "translation ready" solely because English source rows exist in Neon (`published_localized_rows > 0`, `native_reviewer`, and `variant_locked: true` are all mandatory).

---

## Tier Model (Reality Rule for 17 to 200 Languages)

- **Base (`en`):** Global English live base (unprefixed `/`).
- **Tier A — Deep Site (`pilot` / `candidate`):** Full localized routes + native review + full pilot gate + localized sitemap & reciprocal `hreflang`.
- **Tier B — Selective Scale (`candidate`):** Journal + top proven templates, machine draft + native sample review + variant lock before Tier A promotion.
- **Tier C — Journal Only / Limited UI:** Journal briefings only (or `noindex` limited UI) until sustained demand & affiliate proof.
- **Tier D — Future Languages:** Detection & banner offer only, **0 localized URLs** until Feature #79 demand proof passes.
- **Vanity Ban:** Language count vanity is banned. Verified clicks, indexing health, native review capacity, and affiliate revenue decide tier promotion.

---

## Hard BLOCK Rules (Validator Auto-FAIL)

1. Any localized URL serving English fallback body text (fail-closed `404` required when translation is missing or `status != 'published'`).
2. Any server-side `301`/`302` redirect on root `/` based on IP or `Accept-Language`, or any redirect on bots or deep links.
3. Any permanent locale cookie written on **Dismiss** (`Dismiss` is session-only; permanent cookie writes ONLY on explicit switch, explicit second-page click after auto-switch, Undo to `en`, or manual language selector).
4. Any `/api/geo` endpoint logging visitor IP addresses, setting user IDs, or caching cross-user responses.
5. Any language marked `translation_ready: true` while `published_localized_rows == 0` or missing `native_reviewer`.
6. Any multi-region language (`es`, `pt`, `ar`, `zh`, `de`, `fr`) promoted to Tier A without an explicit `variant_locked: true` decision recorded in `languages_registry.json`.
7. Any localized title/meta exceeding its script-aware SERP cap (`Latin/HE/AR <= 60c`, `KO <= 38c`, `JA/ZH <= 32c`).
8. Any currency, country, or passport preference emitted as an indexable query parameter URL (`?currency=`, `?passport=`, `?auto=1`).
9. Any pilot build writing to production Neon `main` instead of an isolated Neon dev branch.
10. Any threshold duplication or version conflict across all 5 Goploraa skills.
11. Any Tier A, Tier B, or wave language missing any of the 7 market ecosystem profiles (`browser_profile`, `search_profile`, `ai_search_profile`, `social_profile`, `affiliate_profile`, `payment_trust_profile`, `legal_privacy_profile`), missing verified StatCounter source/date, or missing required market launch gates (`ko` Naver, `ja` stealth PR disclosure, `de`/`fr` Firefox + strict consent, `ar`/`he` Safari RTL).

---

## Complete 90-Feature Specification (Exact Numbering 1 to 90)

### Group 1. Language Registry (Features 1 to 10)
1. **Language code and variant registry:** Canonical ISO 639-1 code + explicit regional variant (`it-IT`, `he-IL`, `es-ES` vs. `es-419`, `pt-BR` vs. `pt-PT`, `zh-Hant`, `ar` MSA/Gulf) stored in `references/languages_registry.json`.
2. **Script and direction registry:** Exact script family (`Latin`, `Hebrew`, `Arabic`, `CJK`, `Hangul`) and text direction (`ltr` or `rtl`).
3. **Country match map per language:** Multi-country ISO 3166-1 alpha-2 array per locale (`LOCALE_MATCH_COUNTRIES`) from Day 1 (never hardcoded 1:1).
4. **Currency and number format registry:** Primary display currency, symbol, placement, decimal separator (comma vs. dot), and USD reference rule.
5. **Date and time format registry:** Locale-native date format (`DD/MM/YYYY`, `YYYY年M月D日`, etc.), localized month names, and 12h/24h clock rule.
6. **Unit system registry:** Metric (`km`, `°C`) vs. imperial (`mi`, `°F`) per locale.
7. **Font and OG font registry:** Web font stack + verified static TTF/OTF Satori OG font per script family (tested for zero `lookupType: 5 - substFormat: 3` errors).
8. **Tier status A B C D registry:** Explicit readiness tier (`Base`, `Tier A`, `Tier B`, `Tier C`, `Tier D`) tracked separately from `wave_order` and `signal_watch`.
9. **Native reviewer capacity registry:** Named reviewer availability and max weekly reviewed-page cap per language.
10. **Language owner and promotion date registry:** Accountable owner, last audit date, and tier promotion/demotion date log.

### Group 2. Detection and Preference (Features 11 to 20)
11. **Hybrid detection model root only:** Detection runs strictly on bare root `/` on first visit only; never runs on subpaths or deep links.
12. **Browser language signal rule:** Inspect `navigator.languages` primary language first; only act if it matches a live Tier A published locale.
13. **IP country signal rule:** Read country code second from lightweight Edge `GET /api/geo` (`x-vercel-ip-country`) once per session (`sessionStorage` cached). Auto-open with Undo Bar ONLY when **both** browser language AND IP country match; show Banner Offer when only one signal matches. Abort auto-switch if `/api/geo` exceeds `400ms` or user already scrolled/clicked.
14. **Manual override cookie rule:** Explicit manual switch, Language Selector pick, or explicit navigation to a second localized page after auto-switch writes permanent functional cookie `goploraa_locale` (`SameSite=Lax`, 1 year) overriding all detection.
15. **Undo permanent English cookie rule:** Clicking **Undo / Stay in English** on the Undo Bar writes permanent `goploraa_locale=en` and navigates back to `/` via `router.replace("/")` so auto-switch never fires again.
16. **Dismiss session only rule:** Clicking **Dismiss (`✕`)** means *"not now"*—stores dismissal in `sessionStorage` only and NEVER writes a permanent locale cookie.
17. **Bot no redirect rule:** Search bots, preview scrapers, `navigator.webdriver === true`, and internal `goploraa.com` referrers are NEVER redirected; root `/` always returns `HTTP 200` English HTML with zero server-side redirects.
18. **Deep link no redirect rule:** Shared or bookmarked URLs (`/it/itinerary/kyoto-3-days`, `/cost/nepal`, etc.) stay in their exact requested language for every visitor worldwide.
19. **Language country currency passport separation:** Maintain `language`, `country`, `currency`, and `passport` as **4 independent settings** (`goploraa_locale`, `goploraa_currency`, `goploraa_origin`, `goploraa_passport`), never merging them blindly.
20. **Geo endpoint country only no IP log rule:** `GET /api/geo` returns `{ "country": "XX" }` ONLY, sends `Cache-Control: no-store`, logs zero IP addresses, and sets zero user IDs.

### Group 3. Translation Pipeline (Features 21 to 30)
21. **Machine translation draft engine rule:** Automated translation produces `status = 'draft'` only—never publishes directly to live localized URLs.
22. **Glossary lock per language:** Maintain locked travel/brand/UI terminology glossaries per language (brand name `Goploraa` unchanged, consistent tier labels `Budget / Midrange / Comfort`).
23. **Proper name protection rule:** Protect landmark names, airport codes (`FCO`, `MXP`, `TLV`), station names, and official government portal names from mistranslation.
24. **Placeholder protection prices dates URLs:** Protect numeric amounts, currency tokens, ISO dates, URL paths, and JSX/markdown placeholders during translation.
25. **Translation cache in database rule:** Persist approved translations in Neon translation tables (zero runtime on-the-fly LLM/MT translation per page request).
26. **Changed field only retranslation rule:** Track source field hashes so updates retranslate only modified fields rather than overwriting reviewed copy.
27. **Translation cost estimate before batch:** Calculate token/character count and estimated API + review cost before approving any translation batch.
28. **UI dictionary translation workflow:** Versioned typed TypeScript locale dictionaries (`src/lib/i18n/<locale>.ts`) validated for 100% key parity with `en`.
29. **Database content translation workflow:** Structured Neon export → draft translate → native review → transactional upsert into `*_translations` tables with PITR backup recorded.
30. **Journal markdown translation workflow:** Cross-linked to `goploraa-journal-desk` (native markdown files under `frontend/content/journal/<locale>/` passing Rule 41).

### Group 4. Quality Gate (Features 31 to 40)
31. **Native review status gate:** Tier A localized pages require `status = 'published'` with non-empty `reviewed_by` before appearing in live API or sitemap.
32. **Back translation sample check:** Spot-check `>= 10%` of each Tier B/A batch via back-translation to catch subtle factual or numerical drift.
33. **English leak validator:** Automated check fails if untranslated English template prose or English Neon fallback strings appear inside `/it/`, `/he/`, or any non-EN HTML response.
34. **Tone formal or friendly lock:** Lock natural travel register per language (e.g., Italian balanced formal, German formal *Sie*, Japanese polite *desu/masu*, Korean polite *haeyoche*, Dutch direct).
35. **Variant vocabulary lock:** Multi-region languages (`es`, `pt`, `ar`, `zh`, `de`, `fr`) MUST lock primary variant + secondary vocabulary allowance in `languages_registry.json` prior to Tier A promotion.
36. **Legal governing language rule:** Localized `/[lang]/terms` and `/[lang]/privacy` clearly state English as the legal governing version where required while translating full user rights accurately.
37. **Visa fact official source gate:** Every localized `/from/` origin profile cites an official government portal URL + verified check date (YMYL truth).
38. **Safety advisory official source gate:** Cite market-relevant official travel advisories (`Farnesina Viaggiare Sicuri` for `it`, `Israel MFA / NSC` for `he`, `Auswärtiges Amt` for `de`, etc.).
39. **Title length cap by script:** Enforce pixel-safe SERP title caps: `Latin / Hebrew / Arabic <= 60` chars, `Korean <= 38` chars, `Japanese / Traditional Chinese <= 32` chars.
40. **Meta description length cap by script:** Enforce script-safe meta caps: `Latin / Hebrew / Arabic <= 155` chars, `Korean <= 95` chars, `Japanese / Traditional Chinese <= 85` chars (zero mid-word truncation).

### Group 5. Database and API (Features 41 to 50)
41. **Destination translation table rule:** `destination_translations` stores localized destination copy, arrays, monthly notes, and neighborhoods keyed by `(destination_id, locale)`.
42. **Itinerary translation table rule:** `itinerary_translations` stores localized `seo_title`, `h1_title`, `meta_description`, `summary`, `days_json`, `trap_to_avoid`, and `hero_alt` keyed by `(itinerary_id, locale)`.
43. **Origin profile translation table rule:** `origin_profile_translations` stores localized visa rules, departure hubs, holiday windows, food notes, and card tips keyed by `(origin_profile_id, locale)`.
44. **Attraction translation table rule:** `attraction_translations` stores localized attraction titles, descriptions, tips, and category labels for Wave 2+ attraction expansion.
45. **Status draft reviewed published rule:** Every translation row enforces `status IN ('draft', 'reviewed', 'published')`; ONLY `'published'` is served publicly.
46. **Fail closed no English fallback rule:** If `(slug, lang)` has no `'published'` row, Go API returns `404` (never silently returns English text under a localized URL).
47. **API language parameter contract:** Standardize `?lang=<iso>` across Go API read endpoints, defaulting cleanly to `en` when omitted and rejecting invalid codes with `400`/`404`.
48. **API cache key includes language:** Go `ResponseCache` keys include full path + normalized `lang` query parameter so locales never poison each other's cached JSON.
49. **Available locales response for hreflang:** Detail API responses return `available_locales: string[]` listing ONLY locales with `status = 'published'` for that entity.
50. **Branch database pilot rule no production write:** Localhost pilot builds MUST run exclusively against an isolated Neon dev branch (or local Postgres) with zero writes to production Neon `main`.

### Group 6. SEO Localization (Features 51 to 60)
51. **Self canonical per locale:** Every published `/[lang]/...` URL sets `<link rel="canonical">` to its own exact HTTPS locale URL (cross-linked to `seo-indexing-skill` #4).
52. **Reciprocal hreflang published only:** Emit `hreflang` alternates ONLY across locales present in `available_locales` that return HTTP `200`.
53. **X default rule:** Emit `x-default` pointing to the canonical English URL (`https://goploraa.com/...`) on all multi-locale pages.
54. **Sitemap per language rule:** Generate dedicated per-language sitemaps (`sitemap-en.xml`, `sitemap-it.xml`, `sitemap-he.xml`, etc.) containing only `status = 'published'` canonical URLs.
55. **Sitemap index proof rule:** Serve `/sitemap.xml` as a clean XML Sitemap Index once Wave 1 (`it`/`he`) launches, verified HTTP `200` in `live_smoke_check.py`.
56. **Strict 404 invalid locale slug:** Invalid locale prefixes (`/zz/...`), unsupported full-site locales (`/sv/cost/japan` before `sv` is Tier A), and untranslated slugs return strict HTTP `404` + `noindex` (no ancestor `loading.tsx`).
57. **No indexable query parameter locale state:** Currency, country, passport, and undo state MUST NEVER produce indexable query URLs (`?currency=`, `?passport=`, `?auto=1`; cross-linked to `seo-indexing-skill` #102).
58. **Schema inLanguage rule:** Every JSON-LD block (`WebPage`, `Article`, `TouristTrip`, `Dataset`, `FAQPage`) sets `"inLanguage"` matching the active BCP-47 locale.
59. **Localized breadcrumb schema rule:** `BreadcrumbList` emits translated labels and localized canonical URLs (`/it/destinazioni` or `/it/destinations` matching live route path).
60. **Localized OG image and font proof:** Test actual PNG/JPEG `200` responses for every active script (`it` Latin, `he` Hebrew + `₪`→`ILS`, `ja` CJK, `ar` Arabic) before launch.

### Group 7. UX Localization (Features 61 to 70)
61. **RTL layout logical spacing rule:** Use CSS/Tailwind logical properties (`ps-`, `pe-`, `ms-`, `me-`, `text-start`, `border-s-4`) across all shared components so `dir="rtl"` mirrors cleanly.
62. **Icon mirroring rule:** Mirror directional navigation icons (arrows, chevrons, back links) with `rtl:rotate-180`; keep non-directional icons (globe, clock, checkmark) unmirrored.
63. **Bidi isolation prices numbers dates:** Wrap all prices, numeric ranges, currency codes, flight durations, and years in `<bdi dir="ltr">` inside RTL pages.
64. **Table direction and scroll affordance rule:** RTL tables align columns right-to-left with visible horizontal scroll fade hint on the leading (left) edge.
65. **Text expansion layout check:** Verify buttons, pills, tabs, and nav items handle `+35%` text expansion cleanly on `375px` mobile without overflow or clipping.
66. **Long word break check German Finnish:** Enforce safe hyphenation/word-break rules (`break-words` / `overflow-wrap: anywhere` where needed) for German and Finnish compound nouns.
67. **CJK compact layout check:** Verify line-height (`>= 1.65`), letter spacing, and card truncation for Japanese, Korean, and Traditional Chinese typography.
68. **Banner and undo bar zero CLS rule:** Floating `position: fixed` Locale Banner & Undo Bar (`>= 48px` mobile tap targets, `0.00` CLS, `400ms`/interaction abort guard; cross-linked to `ux-ui-skill` #116).
69. **Language selector manual override UI:** Accessible navbar/footer Language Switcher allowing instant manual switching (writing permanent `goploraa_locale` cookie) while preserving current slug if translated or falling back cleanly to target locale home.
70. **Currency only choice UI:** Allow visitors to change display currency (`EUR`, `ILS`, `USD`, etc.) independently of language (`[Keep English · Show EUR]` on Banner Offer + persistent header selector; cross-linked to `ux-ui-skill` #117).

### Group 8. Market Readiness and Tier Gate (Features 71 to 80)
71. **Origin airports per market proof:** Verify real departure airports for each language's primary origin market(s) (`FCO/MXP/VCE` for Italy, `TLV` for Israel, etc.) with zero wrong-country hub leaks.
72. **Passport visa source checked date:** Store official passport visa source URL and ISO checked date per origin market profile.
73. **Holiday window per market proof:** Localize peak travel breaks and national holidays per market (e.g., *Ferragosto* / *Ponti* for Italy, *Pesach* / *Sukkot* / *Chagim* for Israel).
74. **Affiliate locale and currency parameter proof:** Pass active `locale` and `currency` parameters into Aviasales, hotel, eSIM, and tour deep links so landing checkouts match the reader's language and currency.
75. **Payment partner market proof:** Verify supported local cards/payment methods and partner availability before promoting a market to Tier A.
76. **Food note relevance halal kosher vegetarian:** Tailor dietary guidance per market (kosher notes for `he`, halal notes for `ar`/Gulf, local dietary clarity for EU/Asia).
77. **Tier promotion gate indexing clicks quality:** Promote a language to the next tier ONLY when prior wave passes: healthy indexing, `0` soft-404/canonical/`hreflang` errors, real impressions/clicks, `0` runtime errors, native review pass, and `variant_locked: true`.
78. **Tier demotion gate errors thin quality:** Demote or pause a language tier immediately if English leaks, `5xx`/OG crashes, or native-quality failures breach thresholds.
79. **New language demand proof before registry activation:** Any language beyond the initial 17 stays blocked until proven by **4 signals**: GSC country demand, browser-language analytics, affiliate market coverage, and verified native reviewer capacity.
80. **Skill conflict check across growth SEO UX journal localization:** `scripts/validate_localization.py` verifies valid JSON, registry integrity, and **0 conflicts** across all 5 Goploraa skills.
81. **Per language median engagement comparison:** Compare language segments (`it/journal`, `ja/journal`, `es/journal`, `en/journal`, `he/itinerary`, etc.) using **median engaged time** (`PERCENTILE_CONT(0.5)`), `scroll >= 50%` rate, `exit < 10s` rate, Rule 39 CTR, and `lang_switch` rate from the locked GA4 + custom Neon funnel (cross-linked to `goploraa-growth-strategy-skill` #63–#64 for the `>= 30` sessions sample floor and quality bands — zero duplicate thresholds). Feed verified language engagement alongside GSC clicks and indexing health into Tier A/B/C promotion and demotion reviews (#77–#78).

### Group 9. Market Ecosystem Profiles & Completeness Gate (Features 82 to 89)
82. **Browser profile registry per language:** Store verified per-market `browser_primary`, `browser_secondary`, `browser_desktop_risk`, `browser_test_gate`, all-device & desktop verified percentages (`browser_shares_verified`), `browser_share_source` (StatCounter country page URL), `browser_share_period`, and `browser_share_verified_date` in `languages_registry.json`. Never lock estimated percentages as truth; delegate UI rendering pass gates to `ux-ui-skill` #121.
83. **Search engine profile registry per language:** Store `search_primary` (Google), `search_secondary` (Bing unlocking Edge/DuckDuckGo/Ecosia/Qwant/Yahoo), `search_local_engine` (Naver for `ko`, Ecosia for `de`, Qwant for `fr`, Baidu explicitly blocked on `zh-Hant`), `search_index_gate`, `indexnow_required: true`, and verification flags (`webmaster_verified_google`, `webmaster_verified_bing`, `webmaster_verified_local`). Delegate engine index gates to `seo-indexing-skill` #104–#105.
84. **AI search profile registry per language:** Store `ai_discovery_priority`, `ai_surfaces` (ChatGPT Search, Perplexity, Gemini AI Overview, Copilot, Claude, Mistral Le Chat, Naver AI, Ecosia AI), `ai_content_format` (answer-first 40–60 words within script cap, dated local-currency cost table, official source, Rule 39 decision layer), and `ai_prompt_test_cadence`. Delegate AI crawler/citation gates to `seo-indexing-skill` #106 and referral KPIs to `goploraa-growth-strategy-skill` #66.
85. **Social discovery profile registry per language:** Store `social_primary`, `social_secondary`, `messaging_share` (WhatsApp, LINE, KakaoTalk, Telegram, Messenger), `social_content_format`, and `social_account_status` per language. Social is discovery with UTM, website is decision; delegate OG share card checks to `ux-ui-skill` #124, UTM canonical protection to `seo-indexing-skill` #107, and account launch gates to `goploraa-growth-strategy-skill` #66.
86. **Affiliate partner profile registry per language:** Store `affiliate_flight`, `affiliate_hotel`, `affiliate_tours`, `affiliate_esim`, `affiliate_currency`, `affiliate_payment_trust`, `affiliate_disclosure_lang`, and `affiliate_coverage_proof` per language, explicitly flagging live vs. Tier-2-gated partners and localized landing/disclosure gaps. Delegate placement/disclosure UI to `ux-ui-skill` #123 and RPM/partner kill rules to `goploraa-growth-strategy-skill` #67.
87. **Payment trust profile registry per language:** Store `payment_card`, `payment_local` (Pix, iDEAL, Bizum, Swish, Vipps, MobilePay, KakaoPay, Konbini, mada, Bit, Dankort, Verkkopankki), `payment_wallet`, `payment_bnpl`, `trust_support_language`, `trust_cancellation_note`, and `trust_price_display` per language. Goploraa borrows partner checkout trust — zero fake payment badges (`ux-ui-skill` #123).
88. **Legal privacy profile registry per language:** Store `privacy_law` (GDPR/Garante/CNIL/TDDDG/AEPD/APPI/PIPA/LGPD/PDPL/Israel Amendment 13/HK PDPO/TW PDPA), `cookie_consent_mode`, `affiliate_disclosure_text_key`, `data_transfer_risk`, `regulator`, `consent_banner_lang`, `legal_review_status`, and `special_disclosure_rule` (including Japan 2023 Stealth Marketing Act `[PR]` label, Germany *Werbung*, Korea KFTC disclosure). Delegate consent banner equal-reject UI to `ux-ui-skill` #122 and consent-rate sample bias KPI to `goploraa-growth-strategy-skill` #68.
89. **Market readiness profile completeness validator:** `scripts/validate_localization.py` hard-fails if ANY of the 17 languages is missing any of the 7 profile blocks or required fields, lacks verified StatCounter source + date, omits browser or Bing/IndexNow gates, omits Naver gate on `ko`, omits Japan stealth-marketing PR disclosure on `ja`, omits Firefox + strict consent on `de`/`fr`, omits Safari RTL proof on `he`/`ar`, or omits Baidu-blocked policy on `zh`.
90. **Cross language query on English priority queue:** Mine GSC monthly for non-English queries already ranking `#1–#15` on English URLs (e.g., Italian `tour scozia 3/5 giorni` `#2–#3`, German `neuseeland rundreise` `#4`, Hebrew `#5`, French `prix voyage costa rica` `#8.3`) and push those exact destination and itinerary slugs to the **top of that locale's Tier A/B translation queue** for immediate Top-3 capture at launch.

---

## Reference Manuals & Scripts

- [languages_registry.json](./references/languages_registry.json) — Authoritative 17-language registry (`v1.2.0`: `tier` readiness separate from `wave_order`, variant locks, verified Neon source vs. published translation counts, `signal_watch` flags, and all 7 verified market ecosystem profiles)
- [detection_and_pipeline.md](./references/detection_and_pipeline.md) — Features 1 to 40 (Registry, Hybrid Detection + 5 hardening tweaks, Translation Pipeline, Quality Gate)
- [seo_ux_and_market_readiness.md](./references/seo_ux_and_market_readiness.md) — Features 41 to 89 (DB/API Contract, SEO/UX Localization, 16-Language Watch List, Tier Promotion/Demotion Gates, Engagement & 7 Market Ecosystem Profiles)
- [audit_rules_and_thresholds.json](./references/audit_rules_and_thresholds.json) — Machine-readable `v1.2.0` config, script title/meta caps, hybrid detection rules, single-source 5-skill cross-links, market profile schema/gates, and 1–89 validator coverage mapping
- [scripts/validate_localization.py](./scripts/validate_localization.py) — Automated 89-feature, registry completeness, wave-gate, and 5-skill zero-conflict validator
