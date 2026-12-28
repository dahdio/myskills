# Database/API, SEO/UX Localization & Per-Language Market Readiness (Features 41 to 80)

This manual governs **Features 41 to 80** of `localization-skill` (`v1.0.0`).

---

## 1. Database & Go API Localization Contract (Features 41 to 50)

- **Tables:** `destination_translations`, `itinerary_translations`, `origin_profile_translations`, `attraction_translations`.
- **Status Enum:** `draft | reviewed | published`. Public Go API serves **ONLY `status = 'published'`**.
- **Fail-Closed (`#46`):** Missing `(slug, lang)` returns HTTP `404` (never English fallback).
- **Cache Key (`#48`):** Go `ResponseCache` includes normalized `lang` query param in cache key.
- **Hreflang Source (`#49`):** Detail API returns `available_locales: string[]` of published locales only.
- **Neon Branch Pilot Rule (`#50`):** All localhost pilot work runs on an isolated Neon dev branch (`0` writes to production Neon `main`).

---

## 2. SEO & UX Localization Summary (Features 51 to 70)

- **SEO (`#51–#60`, cross-linked to `seo-indexing-skill` #101–#103):** Self-canonical per locale, reciprocal `hreflang` ONLY across published locales + `x-default` → English, per-language sitemaps under XML Sitemap Index, strict HTTP `404` on invalid locale/untranslated slug, zero indexable query-parameter locale state, `"inLanguage"` + localized `BreadcrumbList` JSON-LD, verified static TTF/OTF Satori OG fonts per script.
- **UX (`#61–#70`, cross-linked to `ux-ui-skill` #116–#118):** Logical Tailwind spacing (`ps-`, `pe-`, `ms-`, `me-`, `border-s-4`), `rtl:rotate-180` directional icon mirroring, `<bdi dir="ltr">` around all prices/numbers/dates on RTL pages, RTL table scroll fade on leading left edge, `+35%` text-expansion check, German/Finnish compound word-break guard, CJK compact line-height (`>= 1.65`), Zero-CLS floating Banner/Undo Bar, manual override selector, and 1-click Currency-Only choice.

---

## 3. Per-Language Special Watch List (16 Non-English Languages — Features 71 to 80)

1. **`it` (Italian — Wave 1 Pilot):** `EUR` + USD ref, balanced formal travel tone, Farnesina (`Viaggiare Sicuri`) advisory, hubs `FCO/MXP/VCE`, *Ferragosto* / *Ponti* holiday windows.
2. **`he` (Hebrew — Wave 1 Pilot):** RTL full proof, `ILS` (`₪` DOM / `ILS` OG) + USD ref, kosher dining notes, Israel MFA/NSC advisory, hub `TLV`, *Pesach/Sukkot/Chagim* breaks, bundled `Heebo-Bold.ttf` OG font.
3. **`es` (Spanish — Wave 2 Candidate):** Lock primary variant (`es-ES` vs `es-419`) + secondary vocabulary allowance before Tier A; `EUR` + `USD` ref.
4. **`ja` (Japanese — Wave 2 Candidate):** Polite *desu/masu* tone, `JPY` integer format, `<= 32` char title cap, `YYYY年M月D日`, Golden Week/Obon/Silver Week, bundled `NotoSansJP-Bold.ttf`.
5. **`de` (German — Wave 2 Candidate):** Formal *Sie* lock, long compound word-break check, `EUR`, decimal comma, Auswärtiges Amt advisory; note `140` Neon Germany rows are English source only (`0` German translations yet).
6. **`fr` (French — Wave 2 Candidate):** Formal *vous*, French punctuation spacing, `EUR`, France Diplomatie advisory, *Vacances scolaires*.
7. **`sv` (Swedish — Wave 3 Candidate, `signal_watch: true`):** `SEK`, confirm 28-day demand beyond 1 Netflix post (`aremorden`) before Tier A.
8. **`nl` (Dutch — Wave 3 Candidate):** `EUR`, direct tone, balance high English overlap with Dutch local trust.
9. **`ko` (Korean — Wave 3 Candidate):** `KRW`, polite tone, `<= 38` char title cap, local Korean search query style, `Chuseok`/`Seollal`.
10. **`zh` (Traditional Chinese — Wave 3 Candidate):** Strictly `zh-Hant` (HK `HKD` + TW `TWD`, never Simplified CN), `<= 32` char title cap.
11. **`pt` (Portuguese — Wave 4 Candidate):** Lock `pt-BR` (`BRL`) vs `pt-PT` (`EUR`) with market proof before Tier A.
12. **`ar` (Arabic — Wave 4 Candidate):** RTL (proven by `he`), lock MSA + country currency (`AED`/`SAR`/`QAR`) + Gulf affiliate proof before Tier A; note `280` UAE/SA Neon rows are English source only (`0` Arabic translations yet).
13. **`da` (Danish — Wave 5 Tier C):** `DKK`, Journal-only until sustained demand & affiliate ROI proof.
14. **`fi` (Finnish — Wave 5 Tier C):** `EUR`, long compound words + high case-grammar risk in MT; Journal-only until proof.
15. **`no` (Norwegian — Wave 5 Tier C):** `NOK`, Bokmål (`nb-NO`) locked; Journal-only until proof.
16. **`is` (Icelandic — Wave 5 Tier C):** `ISK`, `þ/ð/æ` font glyph proof; Journal-only until proof.

---

## 4. Tier Promotion & Demotion Gates (Features 77 to 79)

- **Promote ONLY when all pass:** Prior wave indexing healthy · `0` soft-404 / canonical / `hreflang` errors · real impressions/clicks · `0` runtime errors · native review pass · `variant_locked: true` · affiliate locale/currency verified.
- **Demote / Pause immediately if:** Untranslated English leaks into live localized pages, OG/5xx errors spike, or thin/unreviewed translations ship.
- **Future Languages Beyond 17 (Tier D → C/B/A):** Require 4-part demand proof (GSC country + browser language analytics + affiliate coverage + native reviewer capacity).
