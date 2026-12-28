# Discover & Journal UI Integration Reference (Features 99–110)

Bridges **`ux-ui-skill`** and **`goploraa-journal-desk`** (Rules 35–41) so visual restyling NEVER
breaks Google Discover eligibility or Page-1 itinerary authority, and journal publishing NEVER
ships broken UX, contrast, layout, or media.

> **Reference Rule:** Do NOT duplicate editorial pipeline logic from `goploraa-journal-desk`.
> Load `goploraa-journal-desk/SKILL.md` (Rules 35–41) alongside this file whenever auditing
> `/journal`, `/itinerary`, or the homepage journal feed.
> All shared numeric thresholds live in a **single source of truth**:
> [audit_rules_and_thresholds.json](./audit_rules_and_thresholds.json).

---

## Feature #99 — Discover Eligibility Audit (BLOCK on Fail)

A visually polished page that fails Discover technical eligibility is a **BLOCK**, never a `PASS`:
- **Robots Meta:** Must emit `max-image-preview:large, max-snippet:-1` on all indexed `/journal` and `/itinerary` pages.
- **Dual Image Pair:**
  - `og:image` and `twitter:image` MUST be a **`1280x720` JPG** (e.g., `/api/og-jpg?src=<heroWebp>`) — **NEVER WebP OG** and never a decorative social card crop that drops the place hero.
  - On-page hero MUST be **`1280x720` WebP** (`< 200 KB`).
- **Title Separation:** `og:title` / `<title>` = `discoverTitle || seoTitle`; on-page `<h1>` stays distinct and descriptive.
- **Article JSON-LD:** Must output `author` `Person` URL (`/authors/david-h`), `reviewedBy` `Person` URL (`/authors/elena-r`), `publisher` `Organization` + `logo`, and truthful `datePublished` / `dateModified` (update `dateModified` ONLY on substantive content changes).

---

## Feature #100 — Hero Match Gate (BLOCK on Fail)

- Hero asset MUST visually match the exact destination/place in the slug and `relatedDestinations`.
- **Reuse Cap:** Reusing the exact same hero image **`> 2` times** per drop = **BLOCK**.
- **Metadata & Dimensions:** `alt >= 15` chars and place-specific; filename/path contains the place slug; actual rendered image `1280x720`, `aspect-ratio: 16 / 9`, `< 200 KB` WebP.
- **LCP & CLS:** Hero uses `loading="eager"` + `fetchpriority="high"` (hero ONLY; all below-fold images `loading="lazy"`), explicit `width` + `height`, `LCP < 2.5s` mobile, zero CLS.
- **Concrete FAIL Examples UX Must Catch:**
  - Miami coast photo on a Texas post
  - Rome street scene on a Milan post
  - Thailand beach hero on a Singapore / SIA post
  - Generic city skyline on a named specific attraction

---

## Feature #101 — Journal Card Audit

- **Card Title:** MUST render `discoverTitle || seoTitle` — never duplicate a long verbose H1. Must pass **Feature #114 (Absolute Zero Dash Rule)** — zero `—`, `–`, or `-` in card titles or excerpts.
- **Card Excerpt:** MUST render **`verdictBullets[0]`** — 1 concise answer-first verdict bullet, never a long paragraph summary or repeated title. Must pass **Feature #114** (zero dashes/hyphens).
- **Card Media:** `800x450` WebP `< 80 KB`, `aspect-ratio: 16 / 9`, explicit `width`/`height`, place-specific `alt >= 15` chars, zero CLS.
- **Ergonomics & Spacing:**
  - **Mobile (`390px`):** Tap target `>= 48px`, card title `20px`, body/excerpt `16px`, card padding `16px`, title-to-excerpt gap `8px`.
  - **Desktop (`1440px`):** Tap target `>= 44px`, card padding `24px`.
- **Borderless Discipline:** Card border **OR** subtle `6–8%` hairline divider — never double borders.

---

## Feature #102 — Journal Feed Curation Audit

- **Main Feed Purity:** Homepage journal feed and `/journal` (plus `/<lang>/journal`) MUST show ONLY indexed **evergreen** or **fresh timely** articles (`reviewAfter > today + 7 days`).
- **Archive Toggle Separation:** `noindex`, ephemeral, expired, storm/weather alert, live sports match, celebrity gossip, and lottery-result posts belong strictly inside the **Archive** toggle — never polluting the primary evergreen Discover feed.
- **Featured Slot Gate:** Requires `lifespanClass: "evergreen"`, `editorialScore >= 85`, and Hero Match pass.
- **Pillar Balance Caps (Per Feed Page):**
  - `head-to-head`: **max `30%`**
  - Sport / football (`culture-film-sport` sport items): **max `20%`**
  - Exceeding these caps makes the publication read as news churn to Google Discover.

---

## Feature #103 — Answer-First Title Audit (BLOCK on Clickbait)

- `seoTitle` / `discoverTitle` target length **`<= 55–60` visual SERP width**, containing a verified number, concrete rule, or clear outcome, and **ZERO em dashes, en dashes, or hyphens (Feature #114 HARD BLOCK)** — use colon, comma, `to` for ranges, and plain words (`Thailand 3 Day Itinerary: $138 Per Day`, not `3-Day`).
- **Banned Mystery / Clickbait Patterns:** `Trap?`, `Falle?`, `함정?`, `罠？`, `陷阱？`, `Shocking`, `Secret`, `You Won't Believe`, `Must See` (unless directly proven in paragraph 1 with primary data).
- **Date Rule for Warnings:** `Scam Trap` or `Deadline` titles are valid ONLY when the exact date appears in the excerpt AND first 100 words.
- **First 100 Words Contract:** Verdict box sits at the top and answers the title's promise immediately — zero intro fluff. UX audit MUST FAIL clickbait headlines even if a CTR scorer favors them.

---

## Feature #104 — Itinerary Inclusion Audit (Journal Rule 39)

Itineraries rank on Page 1; every journal article UI must funnel authority cleanly into them:
- **Visible Itinerary Data Box:** Every journal article renders a **Verified 3-Day & 5-Day Itineraries** card/data box showing live API cost/day, 3-day & 5-day totals, Day 1–3 route, best month, and 1 trap to avoid. On mobile (`390px`), this box must be accessible/scannable early — never buried unseen at the very bottom.
- **Link Minimums & Anchors:** `>= 2` itinerary links (`-3-days` + `-5-days` URL slugs) and `>= 5` total internal links. Visible anchor text MUST include `Place + Days + Cost/Day` and pass **Feature #114** (zero dashes in visible copy, e.g., `Thailand 3 Day Itinerary, $138 per day` linking to `/itinerary/thailand-3-days`). Generic anchors (`3 day plan`, `read more`, `click here`) = **BLOCK**.
- **Single-Truth Cost Match:** Daily cost displayed in journal UI MUST match the linked `/itinerary/[slug]` live API figure 1:1.
- **Mobile Tables in Verdict / Itinerary Boxes:** Must restructure into stacked cards below **`640px`** — zero horizontal table scroll on phone.
- **Itinerary Page UI (`/itinerary/[slug]`):** Quick Answer Strip within first 100 words, `TouristTrip` + `ItemList` + `FAQ` JSON-LD, and a **reciprocal journal briefings block** linking back to matching evergreen articles.

---

## Feature #105 — Author E-E-A-T UI Audit (BLOCK if Hidden)

- **Visible Byline:** Never hide author or reviewer credits for minimalist aesthetics. Anonymous styling on a high-output travel publication triggers scaled-content distrust in Discover.
- **Live Profile Links:** Byline visibly links author to `/authors/david-h` and reviewer to `/authors/elena-r` (not JSON-LD only).
- **Author Page UI:** Displays real photo, bio, editorial beats, languages covered, social/contact links, and `ProfilePage` + `Person` JSON-LD.
- **Site Trust Footer:** Visible links to `Editorial Policy`, `About`, `Contact`, and rendered `corrections` accountability on articles.

---

## Feature #106 — Discover Performance Audit (Mobile-First Order)

- **Mobile-First Audit Sequence:** Always audit **`390x844` Mobile FIRST**, then **`1440x900` Desktop** (real GSC signal: Mobile CTR `0.9%` at pos `15.3` vs Desktop `0.2%` at pos `36` — mobile is the true Discover surface).
- **Hard Speed Gates:** Mobile **`LCP < 2.5s`**, **`CLS = 0.0`**, non-render-blocking hero image, and **same-PR layout-mirroring skeletons (Feature #113)** — Journal card (`800x450` `aspect-video`), Featured card, Article Verdict + Rule 39 Itinerary Box, Itinerary page, and `/trip-cost-index` (`<700px` mobile card vs desktop table skeleton) must never cause a layout jump on hydration.
- **Sitemap Hygiene:** Main XML sitemap includes indexed evergreen URLs only; ephemeral and `noindex` routes stay excluded.

---

## Feature #107 — Volume & Freshness Audit

- **Daily Indexed Cap:** Hard max **`20` indexed posts/day** (`12–15` recommended). UX audit MUST **FAIL** a feed showing `30+` new indexed cards dated the same day, regardless of visual polish.
- **No Fake Freshness UI:** Render `Updated` badges and bump `dateModified` ONLY when facts, prices, or guidance materially change — never on automated date bumps.

---

## Feature #108 — Journal Publish UX Gate (Rule 41 Reverse Integration)

- `goploraa-journal-desk` **Rule 41** requires loading `ux-ui-skill` rules and thresholds before publish.
- Any UX **BLOCK** (non-WebP hero, WebP OG, missing alt, contrast `< 4.5:1`, mobile tap `< 48px`, horizontal-scroll table `< 640px`, GIF/PNG photo, video missing MP4 fallback/poster/captions, hero mismatch) **FAILS journal publish** automatically.

---

## Feature #109 — Shared Thresholds — One Truth

- [audit_rules_and_thresholds.json](./audit_rules_and_thresholds.json) is the **single machine-readable source of truth** shared by both `ux-ui-skill` and `goploraa-journal-desk` (`validate_journal_post.py` & `daily_quota_rules.json`).
- Shared locked values: contrast `4.5:1 / 3:1`, spacing scale `4/8/16/24/32/48/64`, type scale `1.25` (`16px` floor), tap targets `44px` web / `48px` mobile, hero `1280x720` WebP `< 200 KB`, OG `1280x720` JPG, card `800x450` WebP `< 80 KB`, title visual width `<= 60`, daily cap `20`, hero reuse `<= 2`, featured score `>= 85`, itinerary links `>= 2`, internal links `>= 5`, pillar caps `30% / 20%`.
- **Conflict Gate:** If `daily_quota_rules.json` disagrees with `audit_rules_and_thresholds.json`, the validator **FAILS** immediately and prints the exact conflicting keys.

---

## Feature #110 — Cross-Skill Router

| Active Task / Route | Mandatory Cross-Skill Loading | Non-Negotiable Block Rule |
| :--- | :--- | :--- |
| Auditing `/`, `/journal`, `/<lang>/journal`, `/itinerary`, `/authors` | Load `ux-ui-skill` (`discover_and_journal_ui.md` + core refs) **AND** `goploraa-journal-desk` Rules 35–41 | **BLOCK** if Discover eligibility, Hero Match, Rule 39 itinerary box, or E-E-A-T byline fails — even if visuals pass. |
| Running `/ux-restyle` on Goploraa | Load `design_tokens_and_visual_craft.md` + `discover_and_journal_ui.md` + `goploraa_brand_tokens` | Never replace Goploraa's Limestone/Cream/Terracotta/Pine tokens with generic zinc/Geist, and never strip `seoTitle` cards, itinerary boxes, or author bylines. |
| Running `/ux-media` or `/ux-media convert` | Load `media_images_and_video.md` + `discover_and_journal_ui.md` | Enforce `1280x720` WebP on-page + `1280x720` JPG OG + Hero Match Gate (`<= 2` reuses). |
| Publishing via `goploraa-journal-desk` | Load `goploraa-journal-desk` Rules 1–41 **AND** `ux-ui-skill` (`audit_rules_and_thresholds.json`, `media_images_and_video.md`, `layouts_tables_and_patterns.md`) **AND** `seo-indexing-skill` | **FAIL** `validate_journal_post.py` / `prepublish_gate.py` on any Rule 41 UX/Media/SEO defect or threshold conflict. |
| Modifying any `loading.tsx`, `error.tsx`, `not-found.tsx`, or card link target | Load `ux-ui-skill` (#113, #115) **AND** `seo-indexing-skill` (Features 11–20, 91–100) | **BLOCK** if a skeleton can mask HTTP `404` or `503`, if temporary failure and missing states are mixed, or if any card links to a non-200 / non-canonical URL. |
