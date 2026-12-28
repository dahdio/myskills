# Sitemap and Robots Rules (Features 31 to 40)

## Group 4 — Sitemap and Robots Integrity

1. **Valid XML & HTTP 200 (#31):** `https://goploraa.com/sitemap.xml` must return HTTP `200`, valid XML `<urlset>`, and `application/xml`.
2. **Outage Protection (#32):** `frontend/src/app/sitemap.ts` passes `{ throwOnError: !isBuildPhase }` to `fetchDestinations()` and `fetchGlobalAttractions()`. If Render is unavailable during runtime ISR regeneration, Next.js preserves the previously generated valid sitemap instead of publishing an empty file. Enforced healthy URL count floor: `>= 700` (live baseline: `1,072`).
3. **Canonical HTTPS Only (#33, #35, #36):**
   - Every `<loc>` in `sitemap.xml` MUST begin with `https://goploraa.com`.
   - Zero `http://` URLs, zero `www.` URLs, zero redirecting aliases, and zero duplicate parameter variants.
4. **Noindex Exclusion (#34):**
   - `sitemap.ts` filters `.filter((post) => !post.noindex && post.lifespanClass !== "ephemeral")`.
   - HTML sitemap (`frontend/src/app/sitemap/page.tsx`) filters `.filter((post) => !post.noindex)`.
5. **Truthful `lastmod` & Scalability (#37–#38):**
   - Never bump `updatedAt` / `lastModified` on unchanged pages just to fake freshness.
   - Split cleanly into a sitemap index well before the 50,000-URL / 50 MB limit.
6. **Robots Discovery vs Removal (#39–#40):**
   - `frontend/src/app/robots.ts` allows `/` (disallowing `/api/`) and declares `Sitemap: https://goploraa.com/sitemap.xml`.
   - Never use `robots.txt Disallow` to remove an already-indexed URL from Google — use `<meta name="robots" content="noindex, follow">` so Googlebot can recrawl and drop it.
