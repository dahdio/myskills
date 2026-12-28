# Metadata, Open Graph, Schema Truth, Cost Callback & Itinerary Rules (Features 41 to 70)

## Group 5 — Metadata, Discover & Open Graph Survival (Features 41 to 50)

1. **Titles, Descriptions & Discover (#41–#45, #48–#50):**
   - Unique answer-first titles passing UX Feature #114 (zero em dash, en dash, or hyphen in visible copy).
   - Verdict-first meta descriptions (`<= 155` chars target for journal/itinerary).
   - Emit `max-image-preview:large, max-snippet:-1` on indexed content.
   - Discover journal/itinerary pages emit `1280x720` JPEG `og:image` alongside fast `1280x720` WebP on-page hero (`alt >= 15` chars, declared `width`/`height`, zero CLS).
   - Visible author/reviewer bylines (`/authors/david-h`, `/authors/elena-r`) resolving HTTP `200`.
2. **OG Image Survival (#46–#47):**
   - OG image routes must NEVER return HTTP `500`.
   - Sanitize all text through `frontend/src/lib/og.ts` `sanitizeOgText()` (replaces `≈`, `₪`, `₩`, `₹`, `฿`, `₫` and strips invisible bidi/control characters).
   - Materialize `await img.arrayBuffer()` inside `try/catch` so Satori OpenType errors (`lookupType: 5 - substFormat: 3`) fall back to a guaranteed-safe Latin card returning HTTP `200` `image/png`.
   - Wrap upstream API fetches in `.catch(() => null)` so backend outages return a branded fallback PNG (`HTTP 200`).
   - Test English, Arabic, Japanese/Chinese, Destination, Cost, and Itinerary OG routes live before deploy closure.

## Group 6 — Schema Truth & Dataset License (Features 51 to 60)

1. **Visible Parity (#51–#54, #57–#60):**
   - `Article`, `TouristTrip`, `FAQPage`, `BreadcrumbList`, `ItemList`, `Person`, and `ProfilePage` JSON-LD must match visible DOM content 1:1.
   - Never emit unrendered prices, ratings, or hidden FAQ items.
   - Every URL inside JSON-LD (`author`, `reviewedBy`, `mentions`, `item`, `image`, `license`) must resolve HTTP `200` and canonical HTTPS.
2. **Dataset License Contract (#55–#56):**
   - `buildCostIndexSchema()` in `frontend/src/lib/seo.ts` emits `license: "https://goploraa.com/terms#data-license"` and `isAccessibleForFree: true`.
   - `frontend/src/app/terms/page.tsx` MUST contain `id="data-license"` documenting:
     1. Proprietary dataset ownership by Goploraa.
     2. Permitted non-commercial citation & attribution requirements.
     3. Commercial reuse, scraping, and wholesale redistribution restrictions.
     4. Third-party data source ownership and licensing (Open-Meteo, government immigration portals, booking partners).
   - Never insert CC BY or any open commercial license without explicit user authorization.

## Group 7 — Content Quality, Cost Callback & Itinerary Uniqueness (Features 61 to 70)

1. **Thin Post & Batch Discipline (#61–#64, #70):**
   - Thin boilerplate trend spin-offs without unique verified answers must be rewritten with verified facts + real costs OR marked `noindex: true` before publish.
   - Bulk publish, bulk rewrite, or bulk `noindex` requires a documented batch plan + GSC baseline; never mass-churn zero-impression pages in one blast.
   - Internal related links must point strictly to indexable HTTP `200` canonical URLs.
2. **Cost Formatting Callback Rule (#65–#66):**
   - `syncSummaryCosts()` in `frontend/src/lib/utils.ts` MUST use replacement callback functions (`(_match, tail) => ...`), NEVER template replacement strings (`${cStr}/day$1`) where `$1` inside `$165`, `$115`, `$199`, etc. triggers JavaScript regex capture-group corruption (`comfort65/day`).
   - Regression tests must verify `$8`, `$10`, `$15`, `$19`, `$100`, `$165`, `$199`, non-USD currency strings without `$`, and all 3 tiers (`budget`, `midrange`, `comfort`).
3. **Itinerary Uniqueness Rule (#67–#69):**
   - Every day `highlight` inside an itinerary (`itineraries.days_json`) must be unique (`count(days) === count(distinct highlights)` across all 140 destinations).
   - Day count must match the URL slug (`-3-days` = 3 days, `-5-days` = 5 days).
   - Any replacement day content must be sourced strictly from that exact destination's own `attractions_and_experiences` or `neighborhoods` rows.
