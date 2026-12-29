---
name: ux-ui-skill
description: >-
  Comprehensive UX/UI engineering, design-system, interaction, responsive architecture, media
  optimization, Google Discover + Journal UI integration, SEO indexing status safety, analytics
  event placement & country-aware consent-safe tracking, and Product Decision Override skill
  (v1.7.0, 125 enforced rules). Auto-detects Mobile App, Web App/Dashboard, Responsive Web, or
  Landing Page modes; audits and fixes visual hierarchy, Goploraa & semantic tokens, 8px spacing,
  1.25 type scale, concentric radii, dual tinted shadows, optional toggle-only dark mode (light
  default always), invisible scrollbar with scroll affordance checks (#111), same-PR
  layout-mirroring skeletons that never mask HTTP 404/503 status (#113), absolute zero dash rule
  in all visible copy (#114), UX Indexing Monitoring 1 to 10 cross-linked to seo-indexing-skill
  (#115), Zero-CLS floating Locale Banner & Undo Bar (#116), 4-axis manual
  language/currency/origin/passport switcher UI (#117), full RTL & long-word/CJK layout
  engineering cross-linked to localization-skill (#118), non-blocking CORS-safe analytics event
  placement hooks (#119), country-aware consent-safe tracking without session recording (#120),
  secondary browser rendering gate (#121), local-language equal-reject consent banner gate (#122),
  affiliate trust & no-fake-payment-badge disclosure gate (#123), messaging OG share preview
  gate (#124), and footer/nav link equity cap cross-linked to seo-indexing-skill (#125), OKLCH gradients, WCAG contrast, borderless discipline, inputs/buttons/OTP/sliders/
  dropdowns/toggles/tabs/context menus, tables & density, modals/sheets/drawers, optimistic UI,
  motion timings, billing/quota/permissions, i18n/RTL, typography/icons, WebP/AVIF/WebM/MP4 media
  pipelines with exact cwebp/ffmpeg commands, and Features 99-115 Discover eligibility, Hero Match
  Gate, Journal cards, Rule 39 itinerary boxes, Author E-E-A-T, error state separation, card link
  status truth, and cross-skill single-source thresholds with goploraa-journal-desk,
  seo-indexing-skill, and goploraa-growth-strategy-skill. Use when designing, building, auditing,
  restyling, or reviewing any UI screen, component, form, table, dashboard, landing page,
  journal/itinerary page, loading skeleton, error state, analytics hook, consent banner, or media
  asset.
---

# UX/UI Engineering Skill (`ux-ui-skill` — v1.7.0, 125 Rules)

Turns any screen, component, design system, journal/itinerary experience, localized RTL/CJK layout,
analytics/consent surface, affiliate trust strip, or media pipeline into production-grade,
anti-AI-slop product craft. Enforces **125 concrete UX/UI engineering rules** across **4
auto-detected platform modes**, **9 focused command workflows**, **bidirectional Discover + Journal
integration (Features 99–110)**, **intentional UX, skeleton status safety, copy governance, UX
Indexing Monitoring, Locale/RTL Interface, Analytics/Consent Tracking, Secondary Browser /
Equal-Reject Consent / Affiliate Trust / Messaging OG Share Gates, and Footer/Nav Link Equity Cap
(Features 111–125)**, **Product Decision Overrides**, and a strict **BLOCK / FIX / POLISH** audit contract.

## 1. Auto-Detect Mode (Always Run First)

Before auditing, designing, or restyling, infer the project mode from files, code, routes, or
screenshots (unless overridden by a command flag):

| Mode | Detection Signals | Core Ergonomic Contract |
| :--- | :--- | :--- |
| **Mobile App** | React Native, Expo, Flutter, Swift/Kotlin, Capacitor, mobile-only viewport (`<768px`) | `48px` min tap targets (`52–56px` inputs), 1 primary action per screen, thumb-zone bottom third, bottom tab bar (max 4 tabs + optional center CTA), labels always under icons, no sidebar, no hover-only interactions, card layouts instead of wide tables, `safe-area-inset-bottom` padding. |
| **Web App / Dashboard** | Admin/SaaS routes, sidebar + topbar, data tables, desktop-first workflows (`>1024px`) | Sidebar `240–280px` + Topbar + Content `max-w-1280px`, `44px` min targets, 1 solid primary button (`Add New`) + ghost secondary actions, breadcrumbs for deep pages, pinned table columns/headers, keyboard shortcuts & hover-reveal row actions. |
| **Responsive Web** | Next.js / web apps serving phone + tablet + desktop (e.g., **Goploraa**) | Runs **Mobile + Web checks together** — always auditing **`390x844` Mobile FIRST**, then **`1440x900` Desktop** — across breakpoints: Mobile `<768px` (4 cols, 16px margin, bottom nav, stacked cards), Tablet `768–1024px` (8 cols, master-detail split, side rail), Desktop `>1024px` (12 cols, sidebar, `1280px` max width). Breakpoints follow where content breaks. Uses `@media (hover: hover)` & `@media (pointer: coarse)` guards. |
| **Landing Page** | Marketing hero, pricing, conversion funnel, editorial showcase | Hero = **1 headline + 1 subheadline + 1 primary CTA + 1 visual** (never 3 equal CTAs). Clear 3-second value clarity, intentional typography/font voice, high-impact visual hierarchy, zero generic template blobs. |

## 2. Product Decision Overrides (Goploraa Defaults — Never Nag!)

Explicit product decisions **override generic UX defaults**. During `/ux-audit` and `/ux-restyle`,
**DO NOT** flag the following intentional choices as `BLOCK` or `FIX` (flag ONLY if scroll
affordance, WCAG contrast, keyboard focus ring, or CLS actually fails):

1. **Invisible Scrollbars Are Intentional (#111):** `scrollbar-width: none` / `::-webkit-scrollbar { display: none }` is **PASS** as long as wheel, touch, drag, and keyboard scrolling (`Arrow` / `PageDown` / off-screen `Tab` focus) work AND horizontal rails expose a visual scroll hint (edge fade, peeking next card, shadow edge, or pagination dots). **NEVER** recommend "restore visible desktop scrollbars". *(Exception: wide data tables like `/trip-cost-index` `< 700px` are still **BLOCK** because mobile tables must restructure into stacked cards, not because the scrollbar is hidden.)*
2. **Light Default Always, Dark Mode Optional (#112):** Default theme is **Light Mode ALWAYS** — even when the user's OS is dark. **Do NOT auto-switch** via `prefers-color-scheme: dark`. Dark mode is strictly opt-in (only when a user UI toggle exists or the user explicitly instructs it). **No dark mode = PASS** (not FIX, not POLISH). Only audit dark mode if a dark toggle is built (in which case enforce warm charcoal `#11100F` base, `#1C1917` cards, `rgba(255,255,255,0.08)` hairlines, `87%/60%` text tiers, `90%` photo dimming, `4.5:1 / 3:1` contrast, `localStorage` persistence, and Light default on first visit).
3. **Goploraa Brand Tokens Locked:** Always evaluate against Goploraa's live palette (`--bg-limestone: #F4EFEA`, `--surface-cream: #FAF7F4`, `--accent-terracotta: #C2410C`, `--accent-pine: #14532D`, `--text-charcoal: #1C1917`, `--text-umber: #57534E`) and loaded fonts (`Inter`, `Plus Jakarta Sans`, `Playfair Display`) in `audit_rules_and_thresholds.json#goploraa_brand_tokens`. Never invent a generic zinc/Geist palette.
4. **Lucide Icons Locked:** Keep **Lucide** as Goploraa's single icon library for now — enforce type-locked sizing (`16 / 20 / 24px`) and text-inherited coloring, and **do NOT** flag Lucide as a fail or require switching to Phosphor.
5. **Neumorphic `.neo-card` Surface Locked:** Tactile warm-sandstone `.neo-card` styling is Goploraa's current brand look — **never** flag it as `BLOCK` or `FIX` (at most optional `POLISH` if requested), **unless** contrast (`< 4.5:1` text / `< 3:1` input border), focus ring visibility, or CLS fails.
6. **Same-PR Skeleton Mirroring & Status Safety (#113 + SEO Features 12–17):** Every card, table, or page-layout change MUST update its corresponding loading skeleton in the **same PR / same commit** so skeleton geometry matches live layout 1:1 with zero CLS — **AND skeletons must NEVER mask HTTP 404 or 503 status** (root `app/loading.tsx` and dynamic `[slug]` loading files that flush HTTP 200 before `notFound()` are **BLOCK**; isolate non-404 index skeletons inside `(index)` route groups).
7. **Absolute Zero Dash Rule in All Visible Copy (#114 — HARD BLOCK):** ZERO em dashes (`—`), ZERO en dashes (`–`), and ZERO hyphens (`-`) anywhere in visible copy — including hero, nav, buttons, cards, titles, `seoTitle`, `discoverTitle`, `og:title`, excerpts, verdicts, headings, body articles, compound words, tables, Rule 39 box, labels, errors, empty states, footer, and alt text. No warning tier — **HARD FAIL / BLOCK**. Use colon (`Cost per day: $92`), comma, period, the word `to` for ranges (`$80 to $110`, `Day 1 to Day 3`, `3 to 5 days`), and plain-word rewrites (`well known`, `follow up`, `check in`, `power bank`, `60 second verdict`, `real cost per day`). Functional exceptions ONLY: URLs/slugs, code/CSS/filenames/JSON keys, emails/technical IDs, negative numbers, legal proper names, and exact echoed user search text.
8. **Error State Truth & Card Link Status (#113/#115 Cross-Link):** Temporary failure page (`error.tsx`) MUST show a retry action and clear temporary message; missing page (`not-found.tsx`) MUST show strict HTTP 404, `noindex`, and useful next links — never mix both states. Every card's title, excerpt, image, and link target MUST match its destination page canonical and return HTTP 200 (broken card link = **BLOCK**).

## 3. Cross-Skill Router (Feature #110 — Mandatory Three-Skill Loop)

`ux-ui-skill`, `goploraa-journal-desk`, and `seo-indexing-skill` operate as a **closed three-skill
loop** backed by single-source JSON configs ([audit_rules_and_thresholds.json](./references/audit_rules_and_thresholds.json)
for UX/Media and `../seo-indexing-skill/references/audit_rules_and_thresholds.json` as **7-Day
Monitoring Owner**):

1. **Auditing `/`, `/journal`, `/<lang>/journal`, `/itinerary`, `/authors`, or homepage journal feed:**
   - **MUST load** [discover_and_journal_ui.md](./references/discover_and_journal_ui.md) **AND** reference `goploraa-journal-desk/SKILL.md` **Rules 35–41** **AND** `seo-indexing-skill/SKILL.md` **Features 1–100**.
   - **BLOCK** if ANY Discover eligibility rule, strict HTTP 404/status rule, or card link canonical rule fails — **even if visual design passes**.
2. **Reverse Gate (Feature #108 — Journal Rule 41 & SEO Indexing Cross-Link):**
   - `goploraa-journal-desk` (`validate_journal_post.py`) and `seo-indexing-skill` (`validate_seo_indexing.py`) read shared thresholds directly and FAIL on any UX/Media/Status BLOCK or threshold conflict.
3. **Feature #115 — UX Indexing Monitoring (1 to 10, Cross-Link `seo-indexing-skill` Features 91–100 Owner):**
   1. Daily valid page sample returns HTTP `200` with correct self canonical.
   2. Daily invalid slug sample returns strict HTTP `404` (tested with Googlebot and normal browser UA where possible).
   3. Daily skeleton check on safe index/leaf routes confirms zero CLS and valid `aria-busy` / `aria-hidden`.
   4. Any `loading.tsx` or skeleton change is treated as an **indexing risk change** requiring an approval table and strict-404 proof before deploy.
   5. Root `app/loading.tsx` ban and dynamic `[slug]` loading-mask ban continuously monitored.
   6. Error state truth check: temporary failure retry page (`error.tsx`) stays strictly separate from missing page (`not-found.tsx`).
   7. Card link status sample: journal card, destination card, and itinerary card targets all resolve HTTP `200` canonical.
   8. Contrast (`4.5:1` / `3:1`), tap target (`48px` mobile / `44px` web), zero global `capitalize`, and terracotta accent budget (`<= 3`) verified after any UI deploy during validation.
   9. **UX Indexing Alarms (same-day action):** skeleton masks HTTP `404`, card link broken, valid page renders error state, or invalid page renders HTTP `200` success state.
   10. **Day 7 UX review:** list any UI changes made, attach status proof and CLS proof, and decide next UX phase (e.g., Phase 1A/1B) in `Research/daily_monitoring_template.md`.
4. **Locale Detection & RTL Interface Rules (#116–#118 — Cross-Link `localization-skill` Features 11–20 & 61–70):**
   - **#116 Zero-CLS Floating Locale Banner & Undo Bar:** Render both the Hybrid Detection Undo Bar (after dual-signal auto-open) and the Single-Signal Banner Offer as `position: fixed` floating bars (`0.00` CLS, `>= 48px` mobile tap targets, zero dashes #114, `role="region"` + `aria-live="polite"`). Dismiss (`✕`) writes `sessionStorage` only (never a permanent cookie); Undo writes permanent `goploraa_locale=en`. Abort auto-switch if `/api/geo > 400ms` or user already scrolled/clicked.
   - **#117 4-Axis Manual Selector & Currency-Only Choice UI:** Provide accessible manual override controls separating `Language`, `Country`, `Currency`, and `Passport Origin`—including a 1-click `[Keep English · Show EUR]` (or local currency) action directly on the Banner Offer without forcing a language switch or query-parameter URL.
   - **#118 Full RTL & Text-Expansion/CJK Layout Gate:** Enforce CSS logical properties (`ps-`, `pe-`, `ms-`, `me-`, `border-s-4`, `text-start`), `rtl:rotate-180` directional icon mirroring, `<bdi dir="ltr">` bidi isolation on prices/numbers/dates, RTL table scroll fade on the leading left edge, `+35%` text-expansion resilience, German/Finnish compound word breaks, and CJK compact line-height (`>= 1.65`).
5. **Analytics Event Placement & Country-Aware Consent-Safe Tracking (#119–#120 — Cross-Link `goploraa-growth-strategy-skill` #63–#64 Owner):**
   - **#119 Event Placement & CORS-Safe Non-Blocking Transport:** Wire zero-CLS, passive tracking hooks across all core surfaces (`rule39_view` via `IntersectionObserver` >= 50% visible >= 1s, `rule39_click`, `internal_click` tagged `destination | cost | itinerary`, `affiliate_click` tagged `partner` + `placement`, `lang_switch`, `scroll_depth` at `25/50/75/90%`, `engaged_heartbeat` every `15s` while `document.visibilityState === "visible"`, and `page_exit`). Transport MUST use same-origin proxy (`/api/analytics/track`) or `fetch(..., { keepalive: true })` / `text/plain` `sendBeacon` — **HARD BLOCK** cross-origin `application/json` `sendBeacon` (dropped by browser CORS preflight). **No Microsoft Clarity** or third-party session-recording scripts.
   - **#120 Country-Aware Consent-Safe Tracking Contract:** Enforce strict regional privacy boundaries without degrading LCP/CLS:
     1. **EU / EEA / UK / Switzerland / Brazil (Strict Opt-In):** Default GA4 `analytics_storage: 'denied'`; zero GA4 analytics cookies and zero `localStorage` 7-day return flags (`is_return_7d = NULL`) until explicit **Allow All** or **Analytics = ON**.
     2. **Neon Cookieless Aggregate Before Consent:** First-party Neon funnel events before consent MUST remain strictly cookieless and non-identifying (no IP stored, no User-Agent stored, no cross-site ID; ephemeral in-memory / per-tab session token only).
     3. **Global Privacy Control (GPC):** Honor `navigator.globalPrivacyControl === true` everywhere (`analytics: false`, `marketing: false`).
     4. **7-Day Return Flag (`return_visit_7d`):** Persist and read ONLY when user consent storage (`consent.analytics === true`) is granted.
6. **Market Browser, Equal-Reject Consent, Affiliate Trust & Messaging OG Share Gates (#121–#124 — Cross-Link `localization-skill` #82–#89 Registry Owner):**
   - **#121 Secondary Browser Rendering Gate:** No wave launch without passing the secondary & desktop-risk browsers locked in `localization-skill/references/languages_registry.json#browser_profile` — Safari iOS (sticky header/bottom bar overlap, `100dvh` vs `100vh` scroll jump, date inputs, cookie consent, `sendBeacon`/keepalive delivery, RTL Hebrew/Arabic, font rendering), Samsung Internet (Android perf, dark mode override, ad blocker), Edge desktop (tracking prevention), Firefox desktop (Germany/France/Finland/Netherlands CSS grid & privacy blocking), and Opera / Opera Mini (data compression image/JS degradation).
   - **#122 Consent Banner Local Language & Equal Reject Ease Gate:** Cookie consent banners MUST render in the active page language (zero English leak on `/it/`, `/he/`, `/de/`, `/fr/`, etc.), give **Reject / Allow Needed Only** equal visual/tap prominence to **Allow All** (CNIL / Garante / TDDDG compliance), comply with Zero Dash (#114), and **NEVER pre-tick** optional `functional`, `analytics`, or `marketing` checkboxes inside the preferences modal.
   - **#123 Affiliate Trust & Disclosure Placement Gate (Zero Fake Payment Badges):** Display the partner name visibly before click (no surprise redirect), render local-language affiliate disclosure BEFORE the first affiliate link (including mandatory Japan `[PR]` / `広告` stealth-marketing label on `ja`), place ZERO affiliate strips above the answer/verdict block, and **HARD BLOCK** fake local payment badges (Pix, iDEAL, Klarna, KakaoPay, Apple Pay, mada logos are allowed ONLY when verified partner checkout support exists in `languages_registry.json`).
   - **#124 OG Share Preview Gate (WhatsApp, LINE, KakaoTalk, Telegram, iMessage):** Verify localized `og:title`, `og:description`, and `1280x720` JPEG OG cards render cleanly across the market's primary `messaging_share` apps with script-safe static fonts, sanitized currency symbols, and zero dashes (#114).
7. **Footer & Nav Link Equity Cap (#125 — Cross-Link `seo-indexing-skill` #108 Owner):**
   - **#125 Footer & Nav Link Equity Cap:** Global footer and navbar widgets MUST NOT starve Page-1 money hubs (`/itinerary/*`, `/from/*`, `/trip-cost-index`, `/cost/*`) by funneling disproportionate sitewide internal links into static low-converting footer destination/legal clusters (single-source `> 25%` cap & `<= 2` orphan threshold owned by `seo-indexing-skill` #108 — zero duplicated thresholds).

## 4. Command Workflows (9 Focused Entry Points)

Activate the matching workflow scope when the user invokes a command or requests that domain:

| Command / Intent | Scope & Deliverable | Primary Reference(s) |
| :--- | :--- | :--- |
| `/ux-audit` | Full audit with auto-detected mode across all applicable sections (tokens, layout, components, states, skeletons #113, scroll affordance #111, i18n, media, **+ Discover BLOCK checks on journal/itinerary/homepage routes**, mobile `390x844` first then `1440x900`). **Respects Product Decision Overrides** — never flags hidden scrollbars, light-only mode, Lucide, or `.neo-card` unless affordance/contrast/focus/CLS fails. | All references + `audit_rules_and_thresholds.json` |
| `/ux-audit mobile \| web \| responsive \| landing` | Forces the specified mode and runs the full mode-specific audit (including Discover BLOCK checks & Product Decision Overrides). | All references |
| `/ux-restyle` | **Tokens & visual polish only** — zero theory lecture; outputs exact token updates and code diffs per breakpoint using project brand tokens. **MUST update matching skeletons (#113) in the same diff** and **MUST NOT break** Discover eligibility, `seoTitle` cards, Rule 39 itinerary box, or visible author/reviewer bylines. | [design_tokens_and_visual_craft.md](./references/design_tokens_and_visual_craft.md) + [discover_and_journal_ui.md](./references/discover_and_journal_ui.md) |
| `/ux-input` | Inputs, labels, validation timing, buttons, forms/chunking, OTP, sliders, dropdowns, toggles, star ratings, masked card fields. | [interaction_and_components.md](./references/interaction_and_components.md) |
| `/ux-table` | Data tables, lists, 3-preset density, column/header pinning, truncation, empty dashes, hover/kebab actions, mobile `<640px` / `<700px` container-query card restructure + split mobile/desktop table skeletons (#113). | [layouts_tables_and_patterns.md](./references/layouts_tables_and_patterns.md) |
| `/ux-billing` | Billing pages, Next Charge hierarchy, expiring card warnings, invoices, proration, Quota/Limits (80/90/100%), pricing & trust screens. | [layouts_tables_and_patterns.md](./references/layouts_tables_and_patterns.md) |
| `/ux-empty` | Empty states (4 types), Notion blank-page pattern, first-run onboarding checklists, coach marks, zero-result search, success states. | [layouts_tables_and_patterns.md](./references/layouts_tables_and_patterns.md) |
| `/ux-media` | Full image & video audit (WebP/AVIF/JPG/PNG/SVG/no-GIF, WebM/MP4/AV1, dimensions, KB caps, `srcset`, CLS, alt, **Hero Match Gate <=2 reuses, mandatory `1280x720` JPG OG + WebP on-page hero**, posters, autoplay, captions). **BLOCK** on Discover media failure. | [media_images_and_video.md](./references/media_images_and_video.md) + [discover_and_journal_ui.md](./references/discover_and_journal_ui.md) |
| `/ux-media convert` | Outputs **exact, runnable `cwebp` and `ffmpeg` commands** for every image and video asset (JPG/PNG->WebP, AVIF hero, WebP->OG JPG, MP4->WebM, H.264 compress). | [media_images_and_video.md](./references/media_images_and_video.md) |

## 5. Core Non-Negotiable Laws (Features 1–118 Quick Gate)

Load the deep reference files whenever auditing or implementing that domain. Never violate these
universal guardrails:

1. **Five Semantic Token Pillars (#6–#19):** Color roles by job (locked to Goploraa's live palette), spacing scale (`4, 8, 16, 24, 32, 48, 64` — ban `13, 15, 21`, max 3 values/screen), type scale (`1.25` ratio: `16, 20, 25, 31, 39`, body >= `16px`, heading >= `1.5x` body, 2 core weights), concentric radius (`outer = inner + padding`), and elevation tokens (respecting `.neo-card` override where contrast/focus pass).
2. **60 / 30 / 10 & Borderless Discipline (#20–#34, #112):** `60%` neutral, `30%` secondary surfaces, `10%` accent (max 3 accent elements per screen; `4%` accent-tinted grays). Light Mode is default always; Dark Mode is optional toggle-only (#112). Replace group borders with `24px` space or surface shifts; keep dividers at `6–8%` opacity; reserve visible borders for focus/selection states and `3:1` inputs.
3. **Robin Williams Contrast & WCAG (#28–#29):** No near-twins (`<10%` diff, e.g., `12px` next to `14px`, `16px` under `18px`, grays `<15` lightness points apart). Body, muted & placeholder contrast `>= 4.5:1`; large text (`24px` / `19px` bold), icons & input borders `>= 3:1`.
4. **Ergonomics, Scroll Affordance & Zero-Cruelty Interactions (#35–#61, #111):** Tap targets `>= 44px` web / `>= 48px` mobile; input text `>= 16px` (prevents iOS Safari zoom); labels always outside inputs; validate on **blur**, live-clear on fix; 1 primary solid CTA per screen; disabled buttons explain **why**; never `outline: none`; tables stack to cards `< 640px` (`< 700px` container query); hidden scrollbars (#111) pass when scrolling works + horizontal rails show fade/peek/dots affordance.
5. **Perceived Speed, Mirroring Skeletons & Safe Reversibility (#62–#64, #113):** `<300ms` show nothing; `>300ms` known shape = content-matched L->R shimmer skeleton updated in the **same PR** as every card/layout change (#113, zero CLS, `aria-hidden` + `aria-busy`, `prefers-reduced-motion`, error/retry fallback); `99%`-success actions = Optimistic UI + rollback shake + toast (NEVER for payments/irreversible deletes); soft-delete + 5s Undo toast for routine deletes; Red strictly budgeted for destruction.
6. **Product Identity (#59–#60, #65–#73):** Product-matched loaded fonts (with `tabular-nums`) and one icon library (Lucide locked for Goploraa, sizes `16/20/24px`). Kill gradient-blob floating login cards, vanity dashboard charts, and 50-pencil action columns.
7. **I18N / RTL & Media Integrity (#72, #74–#96):** Budget `+30%` text expansion (`min-width` + padding), locale `Intl` formatting, selective RTL icon mirroring. WebP default images, JPG-only `1280x720` OG images, zero GIFs, zero PNG photos, WebM + MP4 video pair with WebP poster and SRT/VTT captions, strict Hero Match Gate (`<= 2` reuses, place-accurate).
8. **Discover + Journal Integration (#99–#110):** On `/journal`, `/itinerary`, and homepage feeds, enforce `max-image-preview:large`, `1280x720` WebP hero + JPG OG, answer-first `discoverTitle || seoTitle` cards (`<= 60` width) + `verdictBullets[0]` excerpt, evergreen-only main feed + archive toggle, featured `>= 85`, pillar caps `30% / 20%`, Rule 39 itinerary data box + `>= 2` itinerary / `>= 5` internal links + 1:1 live cost match, visible `/authors/david-h` & `/authors/elena-r` E-E-A-T bylines, mobile `LCP < 2.5s` / zero CLS, `<= 20/day` hard cap, no fake freshness, and single-source threshold sync with `goploraa-journal-desk` Rule 41.
9. **Absolute Zero Dash Copy Gate (#114 — HARD BLOCK):** Zero em dashes (`—`), zero en dashes (`–`), and zero hyphens (`-`) in ANY visible copy across UI, titles, cards, tables, alt text, and article body prose (including compound words). Always rewrite naturally in plain words (`to` for ranges, colon/comma/period for pauses); preserve only strictly functional exceptions (URLs/slugs, code/CSS/filenames/JSON keys, emails/IDs, negative numbers, legal proper names, user-typed echo).

## 6. Reference Manuals (Progressive Disclosure)

Read ONLY the manual(s) required for the active command or user task:

- **Visual Craft, Tokens, Goploraa Palette, Optional Dark Mode (#112), Typography, Icons & Contrast (#6–#34, #59–#60, #70–#71, #112):**
  [design_tokens_and_visual_craft.md](./references/design_tokens_and_visual_craft.md)
- **Interactive Controls, Forms, Motion, Invisible Scrollbars (#111), Mirroring Skeletons (#113), Absolute Zero Dash Copy (#114), Notifications, Undo & Gestures (#35–#54, #61–#64, #111, #113, #114):**
  [interaction_and_components.md](./references/interaction_and_components.md)
- **Responsive Grids, Tables, Containers, Billing/Quota/Share, AI/Kanban/Multiplayer, Archetypes & I18N (#1–#5, #55–#58, #65–#69, #72–#73):**
  [layouts_tables_and_patterns.md](./references/layouts_tables_and_patterns.md)
- **Image & Video Formats, Budgets, Hero Gate, Accessibility & Conversion Commands (#74–#96):**
  [media_images_and_video.md](./references/media_images_and_video.md)
- **Google Discover, Journal Cards, Rule 39 Itineraries, E-E-A-T & Cross-Skill Router (#99–#110):**
  [discover_and_journal_ui.md](./references/discover_and_journal_ui.md)
- **Single-Source Machine-Readable Thresholds, Goploraa Tokens, Overrides & Budgets (Shared with Journal Rule 41):**
  [audit_rules_and_thresholds.json](./references/audit_rules_and_thresholds.json)

## 7. Mandatory Audit Output Format (Feature #97)

Every audit or review response MUST follow this exact structure — never emit vague advice like
"make it cleaner", and never flag Product Decision Overrides as defects:

```markdown
## UX/UI Audit Report

- **Detected Mode:** Mobile App | Web App / Dashboard | Responsive Web | Landing Page
- **Platform:** <Next.js / React Native / Web / etc.>
- **Viewport(s):** <e.g., 390x844 Mobile (first), 1440x900 Desktop>
- **Theme Mode:** Light (Default) | Light + Dark Toggle
- **Overall Score:** PASS | FIX | BLOCK

### 1. Priority Queue
1. **BLOCK** — Ship-stoppers (Discover eligibility failures, Hero Match/OG JPG fails, hidden E-E-A-T bylines, missing/buried Rule 39 itinerary box, **any em dash `—`, en dash `–`, or hyphen `-` in visible copy (#114)**, contrast fails, broken mobile inputs/zoom, `outline: none`, mobile wide tables `<700px`, trapped scroll / zero-hint horizontal rails, stale skeletons causing CLS > 0, security/permissions leaks, broken iOS video, destructive UX traps).
2. **FIX** — Structural & usability defects (off-scale spacing/type, missing blur validation, wrong notification surface, missing loading width lock, missing `@media (hover: hover)` guards, unpersisted filter URL state).
3. **POLISH** — Craft & micro-UX upgrades (concentric radii, micro-motion timings, View Transitions, tabular numerals, scroll edge fades).

### 2. Fail List (Current vs Required)
| Priority | Feature # | Area | Current | Required |
| :--- | :--- | :--- | :--- | :--- |
| BLOCK | #113 | Skeleton Mirror | `h-48` skeleton vs `aspect-video` card | Update skeleton in same PR to `aspect-video` 16:9 (zero CLS) |

### 3. Fix List (Exact Token / px / Ratio / CSS)
- Exact tokens, dimensions, contrast ratios, ARIA attributes, or CSS rules for each fail.

### 4. Code Diff (Before / After)
```diff
- <broken markup or CSS>
+ <fixed markup or CSS>
```

### 5. Tokens to Add
- Exact CSS variables / Tailwind theme tokens required (extending project brand tokens, never replacing them).
```

> **Rule for `/ux-restyle`:** Skip theoretical explanations; jump directly to the Header Summary,
> Tokens to Add, and Before/After Code Diffs grouped per breakpoint (including updated skeletons
> per #113 and preserving Discover & Rule 39 invariants).
>
> **Rule for `/ux-media convert`:** Output exact runnable `cwebp` and `ffmpeg` commands grouped by
> asset type (Hero, Card, Avatar, OG JPG, WebM Video, MP4 Fallback).
