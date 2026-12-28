# Goploraa Journal Editorial Style, Localization Map & 23-Rule Schema Reference

## 1. Tier-1 Localization Map (29 Countries via 16+1 Language Packs)

Full per-country configuration (currency, spelling, date format, units, origin airports, RTL,
fallback language) lives in [localization.json](./localization.json) covering all **152 tracked
countries** (29 Tier 1 + 51 Tier 2 + 72 Tier 3).

### Production Rollout Waves
- **Wave 1 (Launch Now, Highest Return: 7 packs -> 18 Tier-1 countries):**
  - `en` (`/journal/`): US, CA, AU, NZ, GB, IE, SG, HK
  - `es` (`/es/journal/`): ES
  - `de` (`/de/journal/`): DE, AT, CH, LU
  - `fr` (`/fr/journal/`): FR, BE, LU, CH, CA
  - `it` (`/it/journal/`): IT, CH
  - `pt` (`/pt/journal/`): PT (plus BR later from Tier 2)
  - `nl` (`/nl/journal/`): NL, BE (nl-BE)
- **Wave 2 (High Income, English Fallback First for Gulf & Israel):**
  - `ja` (`/ja/journal/`): JP (`ja-JP`, JPY, `YYYY-MM-DD`)
  - `ko` (`/ko/journal/`): KR (`ko-KR`, KRW, `YYYY-MM-DD`)
  - `zh` (`/zh/journal/`): HK (`zh-Hant-HK`, Traditional Chinese ONLY, never Simplified) & SG (`zh-Hans-SG`)
  - `ar` (`/ar/journal/`, **RTL**): QA, SA, AE (`ar-QA`, `ar-SA`, `ar-AE`)
  - `he` (`/he/journal/`, **RTL**): IL (`he-IL`)
- **Wave 3 (Nordics & Iceland, publish `en-GB` first and add native within 48h for local trends):**
  - `da` (`/da/journal/`): DK (`da-DK`, DKK)
  - `fi` (`/fi/journal/`): FI (`fi-FI`, EUR)
  - `no` (`/no/journal/`): NO (`nb-NO`, NOK)
  - `sv` (`/sv/journal/`): SE (`sv-SE`, SEK)
  - `is` (`/is/journal/`): IS (`is-IS`, ISK)

### Critical Local Differences to Enforce
- **English spelling:** US uses `vacation`, `center`, USD first. UK, AU, NZ, IE use `holiday`,
  `centre`, and local currency first.
- **Units:** US uses miles and Fahrenheit. Canada is mixed (metric with Fahrenheit in brackets).
  All other Tier-1 countries use km and Celsius.
- **Dates:** US is `MM/DD/YYYY`. Japan and Korea use `YYYY-MM-DD` in formal contexts. Most others
  use `DD/MM/YYYY` or `DD.MM.YYYY`.
- **Currency display:** DE, FR, ES, IT, PT, NL, AT, FI, IE, BE, LU use EUR with comma decimals
  in local language (e.g., `1.200,50 EUR`). **Switzerland ALWAYS uses CHF, never EUR**, and emits
  `de-CH`, `fr-CH`, and `it-CH` hreflang entries.
- **Belgium & Luxembourg:** Never pick one language only. Emit `fr-BE` + `nl-BE` for BE, and
  `fr-LU` + `de-LU` for LU.
- **RTL (`ar`, `he`):** Require `dir="rtl"`, mirrored affiliate strip, and numbers/prices kept LTR.

## 2. Headline Formulas (Standard vs. Sensitive Topics)

### Standard Briefings (Rule 6: Hook + Curiosity Gap + Payoff)
1. **HOOK:** Stops the scroll immediately.
2. **CURIOSITY GAP:** Creates a clear reason to click.
3. **PAYOFF:** States the concrete data or savings inside.

### Sensitive Topics (Rule 19: Death, Outbreak, Disaster, Crime)
Set `sensitiveTopic: true`. Use a calm, factual, non-hype title (ban sensationalist words like
"shocking", "epic", "insane", "unmissable"). Keep affiliate links strictly below helpful facts,
official sources, and FAQ. Explicitly state that private homes and ranches are NOT visitable on
any tribute/filming post, and close respectfully.

## 3. Exact YAML Frontmatter Schema (All 23 Rules)

```yaml
---
slug: example-briefing-slug
lang: en # en | es | de | fr | nl | da | fi | no | sv | it | ja | ko | zh | is | pt | he | ar
translationGroup: optional-shared-id-for-reciprocal-hreflang
title: "Descriptive On-Page H1 Title for SEO Depth (Zero Em-Dashes)"
seoTitle: "Explicit Keyword | Clear Benefit + Curiosity Loop (<= 55-60 chars CTR <title>)" # Rule 33 (v3.1): frontloaded SERP CTR title tag
subtitle: "Crisp sub-headline stating exact scope and departure market."
excerpt: "140 to 165 character meta description with verified figures."
pillar: trending-now # trending-now | where-and-when | real-budgets | head-to-head | visa-and-logistics | culture-film-sport
trendPhrase: "exact searched phrase from Google Trends (REQUIRED for pillar: trending-now)"
trendGeo: "US" # 2-letter ISO geo (REQUIRED for pillar: trending-now)
trendWindow: "24h" # 4h | 24h | 48h | 7d (REQUIRED for pillar: trending-now)
trendVolume: "1M+" # e.g. 20K+, 100K+, 1M+ (REQUIRED for pillar: trending-now)
trendSource: "New York Times" # Official/news source shown on Trends (REQUIRED for pillar: trending-now)
tags: ["US", "en", "trending-now"] # Optional tags for geo, language, and theme (never multi-pillar)
publishedAt: "2026-12-23"
updatedAt: "2026-12-23"
reviewAfter: "2027-03-23" # Rule 21: 7d outbreaks, exact event deadline, 90d costs/seasonal
editorialScore: 85 # Rule 26-32: 100-pt editorial rubric score (publish threshold >= 65)
lifespanClass: "evergreen" # Rule 28: evergreen (90d+) | timely (7-30d) | ephemeral (<=72h, max 20% of drop)
serpType: "travel-guides-forums" # Rule 27: verified winnable SERP class
noindex: false # Rule 28/29: set true automatically after reviewAfter on ephemeral posts
readTimeMinutes: 6
author: "David H. (Goploraa Editorial Desk)" # Rule 22: named human accountability
authorRole: "Travel Data & Cost Verification Lead"
reviewer: "Elena R. (Travel Data Verification Editor)" # Rule 22: named fact-checker
corrections: [] # Rule 22: dated list of corrections if updated
heroImage: "https://images.goploraa.com/destinations/<slug>/hero-...-1200w.webp"
heroAlt: "Localized descriptive alt text naming the real place and scene (min 15 chars)"
featured: false
sensitiveTopic: false # Rule 19: true for death, outbreak, disaster, or crime
ymylCategory: "none" # Rule 20: none | health | visa | lottery | finance | safety
claimDeadline: "optional-YYYY-MM-DD-for-lottery-or-visa-deadlines"
ymylDisclaimer: "Required when ymylCategory != none: official portal, check date, plain disclaimer."
alertBanner: "Optional top verification banner."
verdictSummary: "2 to 3 sentence plain verdict with exact numbers and who should skip."
verdictBullets:
  - "Verified winner or fact #1."
  - "Verified cost or timing rule #2."
  - "Practical warning #3."
relatedDestinations: ["slug-1", "slug-2"]
relatedCompareSlug: "optional-a-vs-b"
affiliateDestination: "primary-destination-slug"
sources:
  - "Official Primary Source Name (Date) - official domain"
faq:
  - q: "Real traveler question?"
    a: "Direct factual answer backed by verified numbers."
---
```

## 4. Validator-Enforced Mechanical Rules (Rules 2, 3, 23, 24)
Never audit these manually; run `python scripts/prepublish_gate.py`:
- Zero em-dashes (`U+2014`) and zero escaped `\$` (exact line numbers reported).
- Zero banned AI clichés across **EN, ES, FR, DE, IT, PT, and NL** (exact line numbers reported).
- Accessibility: localized `heroAlt` >= 15 chars, no generic anchor text (`click here`, `read more`,
  `here`, `link`, `ver más`, `hier klicken`, `cliquez ici`), no H1 in body, no skipped heading
  levels (`##` -> `####`).
- Cross-file `translationGroup` verification: unique canonical per locale, reciprocal hreflang
  alignment, valid FAQ Q&A items, matching OG locale, and valid internal links + live API slugs.
