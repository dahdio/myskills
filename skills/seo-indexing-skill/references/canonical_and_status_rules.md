# Canonical Ownership, Status Code Truth & Backend Reliability (Features 1 to 30)

## Group 1 — Canonical and URL Truth (Features 1 to 10)

1. **Root Layout Ban (#1):** `frontend/src/app/layout.tsx` MUST set `metadataBase: new URL(SITE_URL)` only and NEVER define `alternates.canonical`. Because Next.js shallow-merges `alternates` across parent/child segments, a root canonical leaks `https://goploraa.com/` onto every child route that omits `alternates`.
2. **Self-Referencing Canonicals (#2–#4):**
   - Homepage (`app/page.tsx`): `alternates: { canonical: "/" }`.
   - Every static route (`/about`, `/best-places`, `/contact` via `contact/layout.tsx`, `/cost`, `/destinations`, `/disclosure`, `/explore`, `/from`, `/itinerary`, `/methodology`, `/near`, `/privacy`, `/sitemap`, `/terms`, `/trip-cost-index`): explicit self-referencing `alternates.canonical`.
   - Dynamic routes (`/destinations/[slug]`, `/cost/[slug]`, `/itinerary/[slug]`, `/attractions/[slug]`, `/things-to-do/[dest]`, `/things-to-do/[dest]/[slug]`, `/from/[origin]`, `/from/[origin]/[slug]`, `/near/[city]`, `/best-places/[slug]`, `/compare/[slug]`, `/authors/[slug]`): validate entity first, then set canonical from the validated slug.
   - Localized journal routes (`/[country]/journal`, `/[country]/journal/[slug]`): always canonicalize to `/${country}/journal...`, never to English.
3. **Hreflang & Protocol Hygiene (#5–#10):**
   - Hreflang maps must be reciprocal and include `x-default`. Omit missing locales cleanly rather than inventing broken alternates.
   - All canonicals and internal links use `https://goploraa.com/...` directly (one-hop 301 from `http://` and `www.` only; zero redirect chains in internal links).
   - Pagination and filter query URLs must never spawn competing duplicate indexable copies.

## Group 2 — Status Code Truth & Streaming Rules (Features 11 to 20)

1. **Strict Status Matrix (#11–#15):**
   - Valid route → **HTTP 200** + self canonical.
   - Nonexistent slug → **Strict HTTP 404** + `<meta name="robots" content="noindex">` + clean recovery UI.
   - **Soft 404 BANNED (#13):** HTTP `200` with "Not Found" text or `NEXT_HTTP_ERROR_FALLBACK;404` is a hard BLOCK.
   - **False 404 BANNED (#15):** Transient backend `5xx`, `429`, timeout, or socket reset must NEVER return `null` into `notFound()`. Return stale ISR `200` cache or temporary `503`/error boundary.
2. **Streaming & `loading.tsx` Ban (#16–#17):**
   - Root `src/app/loading.tsx` is **BANNED** because it wraps the entire app in `<Suspense>` and flushes HTTP `200` headers before any dynamic `notFound()` runs.
   - Dynamic `[slug]` segments and ancestor folders wrapping dynamic `[slug]` routes MUST NOT contain `loading.tsx`.
   - Preserve Rule 113 skeletons on safe non-404 index pages by isolating index `page.tsx` + `loading.tsx` inside Next.js `(index)` route groups (`compare/(index)/`, `journal/(index)/`, `things-to-do/(index)/`) and keeping leaf non-404 skeletons (`explore/`, `near/me/`, `trip-cost-index/`).
3. **Error vs Missing Separation (#18–#20):**
   - `src/app/error.tsx` handles temporary failures with a Retry CTA and clear temporary messaging.
   - `src/app/not-found.tsx` handles genuine missing URLs with helpful links and `noindex`.
   - Every dynamic route calls `notFound()` inside BOTH `generateMetadata()` and the page component on invalid slugs.

## Group 3 — Backend Failure Classification & Retry Policy (Features 21 to 30)

1. **Strict Classification (#21–#23):**
   - HTTP `404` from Go API → genuine missing → return `null` immediately in **1 attempt (0 retries)**.
   - HTTP `429`, `500`, `502`, `503`, `504`, `520`–`524`, `TypeError` (`UND_ERR_SOCKET` / `ECONNRESET`), `TimeoutError`, `AbortError` → transient → retry, then throw `UpstreamApiError`.
2. **Safe Retry Budget (#24–#26):**
   - Retry **ONLY safe idempotent methods (`GET`, `HEAD`)**. Never blindly retry `POST`, `PUT`, `PATCH`, `DELETE`.
   - Max `3` attempts (`8s` initial timeout, `10s` retry timeouts, `300ms` & `900ms` jittered backoff) — total budget under `30s` instead of `300s` hangs.
   - **NEVER inject hop-by-hop headers** (`Connection: close` is prohibited in HTTP/2 and HTTP/3).
3. **ISR, Sitemap & OG Preservation (#27–#30):**
   - Throwing `UpstreamApiError` during background ISR causes Next.js to preserve the last good cached HTTP `200` page and last valid `sitemap.xml` (`throwOnError: !isBuildPhase`).
   - OG routes catch `UpstreamApiError` and serve a valid branded fallback PNG (`HTTP 200`).
   - Track runtime errors per 1,000 requests post-deploy against the pre-fix baseline (`891` fetch failures in 7 days).
