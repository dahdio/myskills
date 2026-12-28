# Deploy Smoke, Search Console & 7-Day Monitoring Owner Spec (Features 71 to 100)

## Group 8 — Journal and Locale Indexing (Features 71 to 80)

- Cross-linked directly with `../goploraa-journal-desk/SKILL.md` (Rule 41 & Journal Indexing Monitoring 1 to 10).
- Every localized journal article canonicalizes to its own locale URL (`/[lang]/journal/[slug]`) with reciprocal `hreflang`.
- `noindex` journal posts are excluded from `sitemap.xml`, `/sitemap`, main `/journal` feed, and related reading cards (visible only under clearly labeled Archive toggle).
- Rule 39 itinerary box links and Article JSON-LD `about`/`mentions` itinerary URLs must all resolve HTTP `200` canonical.

## Group 9 — Process, Merge Gate & Live Production Smoke (Features 81 to 90)

1. **Database Migration Restore Point (#82):** Before running ANY database migration on Neon (even when told "implement all"), record the Neon project PITR restore window (`history_retention_seconds`) or create a named restore/backup branch first. Never run instant restore on production as a preview — create a separate restore branch for historical comparisons.
2. **Merge Gate Approval Table (#81):** Before pushing to `main`, present the diff summary against baseline, automated test results, and final release gate table for explicit approval.
3. **Live Production Smoke Test (#83–#85, #90):** After every production deploy reaches `READY` on Vercel, run:
   ```powershell
   python .agents/skills/seo-indexing-skill/scripts/live_smoke_check.py --commit <sha> --deployment <dpl_id> --save Research/smoke_runs/
   ```
   Confirm:
   - All 23+ canonical routes return HTTP `200` + exact self canonical.
   - All 12 dynamic route types return **strict HTTP `404` + `noindex`** on invalid slugs for **both `Googlebot/2.1` and normal browser UA**.
   - `sitemap.xml` returns HTTP `200`, valid XML, healthy URL count, zero `http://`/`www.`, and excludes `noindex` posts.
   - All 6 OG PNGs (EN, AR, JA, destination, cost, itinerary) return HTTP `200` valid `image/png`.
   - Cost sample (`/destinations/nepal` `$165/day`) and itinerary sample (`/itinerary/boston-5-days` Day 4 unique) pass.
   - Vercel runtime logs show 0 OG 5xx and 0 unhandled errors.
4. **Search Console Discipline (#86–#89):**
   - Click **Validate Fix** ONLY after live strict status proof passes — never after local build only.
   - Click Validate Fix on **Server error (5xx)**, **Alternate page with proper canonical tag**, and **Datasets → Missing field "license"**.
   - Leave **Page with redirect** (intentional `http`/`www` → `https://goploraa.com`) and **Excluded by `noindex` tag** (intentional expired storm + 28 thin posts) untouched.
   - Treat **Crawled - currently not indexed** as quality selection; improve templates steadily, never force bulk indexing.

## Group 10 — 7-Day Monitoring Owner System (Features 91 to 100)

`seo-indexing-skill` is the **single owner** of monitoring thresholds and the 7-day post-fix review gate (cross-linked by `goploraa-journal-desk` Journal Indexing Monitoring 1–10 and `ux-ui-skill` Feature #115).

### Recorded Pre-Fix Baseline (2026-12-28, Commit `83e5545`)
- Vercel runtime `[TypeError: fetch failed]` (7d): **891**
- Vercel `opengraph-image` 5xx (7d): **17+**
- Search Console `Server error (5xx)`: **3**
- Search Console `Alternate page with proper canonical tag`: **1** (17 un-canonicalized sitemap routes)
- Search Console `Excluded by 'noindex' tag`: **3** (expected rise as 44 storm + 28 boilerplate posts recrawl)
- Search Console `Crawled - currently not indexed`: **381**
- Search Console `Indexed pages`: **1,740**
- Search Console `Datasets Missing field "license"`: **1** (`/trip-cost-index`)
- Sitemap canonical HTTPS URL count (post-fix `9f071e5`): **1,072**

### Alarm Thresholds (Feature 96 — Same-Day Escalation)
| Signal | Alarm Trigger | Expected / Normal (NOT Alarm) |
| --- | --- | --- |
| Valid page status | Any valid page returns `404` or `500` live | HTTP `200` + self canonical |
| Invalid slug status | Any invalid slug returns `200` live (soft 404) | Strict HTTP `404` + `noindex` |
| OG image route | Any OG route returns `500` or non-PNG/JPG | HTTP `200` valid image |
| Sitemap health | Empty or sharp unscheduled URL count drop | Stable near `1,072` (changes only on planned publish) |
| Runtime fetch errors | Persistent failures without retry recovery | Isolated Render cold-start socket reset recovered by retry |
| Indexed / Crawled-not-indexed | — | Small daily indexed movement & slow crawled-not-indexed movement |
| Excluded by `noindex` | — | Gradual rise from intentional 44 storm + 28 thin posts |

### Validation Freeze Rule (Feature 99 — HARD FAIL on Breach)
During active Search Console validation:
- **BANNED:** Bulk title changes, bulk URL changes, bulk canonical changes, bulk `noindex` changes, bulk rewrites, bulk backfills, or unapproved root/dynamic `loading.tsx` edits.
- **ALLOWED:** Critical bug fixes (with full live smoke table) and small high-quality journal batches passing the full Rule 41 gate.

### Day 7 Review Hard Gate (Feature 100)
A critical indexing deploy **cannot close** without a completed Day 7 review comparing baseline vs. Day 7 metrics (5xx, soft 404, alternate canonical, dataset license, indexed, crawled not indexed, runtime errors per 1,000 requests), validation status of all 3 GSC issues, next infrastructure/editorial action, and permanent prevention rule confirmation. Use `Research/daily_monitoring_template.md`.
