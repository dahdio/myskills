# UX/UI Engineering Skill (`ux-ui-skill` — 114 Official Features)

A complete, opinionated, **114-rule** UX/UI design engineering, media optimization, Google
Discover + Journal UI integration, and Product Decision Override skill for Antigravity. Lives
alongside `goploraa-journal-desk` in `Goplora/.agents/skills/` and is auto-discovered across the
workspace via `F:\BestPlaces\.agents\skills.json`.

Both skills form a **closed bidirectional loop**:
- `ux-ui-skill` (Features 99–114) enforces Google Discover eligibility, Hero Match Gate, Rule 39 itinerary boxes, Author E-E-A-T, intentional hidden scrollbars with affordance, light-default optional dark mode, same-PR layout-mirroring skeletons, and the **Absolute Zero Dash Rule (#114)** — it will **BLOCK** any design, copy, or restyle that violates them.
- `goploraa-journal-desk` (Rule 41) loads `ux-ui-skill`'s single-source `audit_rules_and_thresholds.json` — it will **FAIL** publish on any UX, media, card, contrast, tap-target, or mobile-table violation, or on any threshold conflict.

## Product Decision Overrides (Goploraa Defaults)

Audits respect Goploraa's intentional brand choices and never flag them as `BLOCK` / `FIX`:
- **Hidden scrollbars (#111):** Intentional — PASS when scrolling works + horizontal rails show fade/peek/dots affordance.
- **Light Mode default always (#112):** Ignore OS `prefers-color-scheme`; Dark Mode is optional UI-toggle / explicit-instruction only (no dark mode = PASS).
- **Goploraa brand palette locked:** Limestone (`#F4EFEA`), Cream (`#FAF7F4`), Terracotta (`#C2410C`), Pine (`#14532D`), Charcoal (`#1C1917`), Umber (`#57534E`).
- **Lucide icons locked:** Enforce `16/20/24px` sizing and text-inherited coloring; never force switch to Phosphor.
- **Neumorphic `.neo-card` locked:** Intentional brand style; only flag if contrast, focus ring, or CLS fails.
- **Absolute Zero Dash Rule (#114):** Zero em dashes (`—`), zero en dashes (`–`), and zero hyphens (`-`) anywhere in visible copy (UI, titles, cards, tables, alt text, and article body prose including compound words). Hard FAIL; functional exceptions only.

## Feature Map (1–114)

1. **Modes & Platform Ergonomics (#1–#5):** Auto-Detect Mode, Mobile App Mode, Web App / Dashboard Mode, Responsive Web Mode (Goploraa default, mobile `390x844` first then desktop `1440x900`), Landing Page Mode.
2. **Design Tokens, Color, Optional Dark Mode, Gradients & Contrast (#6–#34):** Semantic Color Roles (with Goploraa Brand Token Lock), 8px Spacing Scale, Inside vs Between Proximity, Padding Follows Type, 8px Grid Overlay, 1.25 Modular Type Scale, 1.5x Heading Hierarchy, Dynamic Line Height, 2 Font Weights, 16px Body Floor, Tabular Numbers, Concentric Radius, Dual Tinted Shadows, Elevation Scale, Real Dark Mode Spec (when toggled), 60/30/10 Color Split, 4% Tinted Grays, Blur Test, OKLCH Gradients, Middle Stop, Dark Gradient Grain, Close-Lightness Text Gradients, WCAG 4.5:1 / 3:1 Contrast Audit, Robin Williams Difference Audit, Borderless Space Discipline, 6–8% Hairlines, Inset Row Dividers, Horizontal-Only Tables, Borders Reserved for State & Inputs.
3. **Interactive Controls, Forms, Motion & Micro-UX (#35–#54, #61–#64):** Outside Labels, Input Sizing & 16px Anti-Zoom, 3:1 Rest Borders, 2px Offset Focus Ring, Blur-Then-Live Errors, Smart Caret, Paste Cleaning, Semantic Type/Autocomplete, Button 6 Rules, Single-String 6-Box OTP + 30s Cooldown + Instant Feedback, Extended-Hit Snapping Sliders, Edge-Flipping Keyboard/Search/Virtualized Dropdowns, Morphing Accessible Optimistic Toggles, Star Ratings, Masked Credit Cards, Spring Tabs, Edge-Flipping Context Menus with Hover-Intent Triangle, Delayed Arrow Tooltips, Hick's & Fitts's Law, Optimistic UI, Content-Matched Skeletons, 4-Volume Notifications (Toast/Banner/Modal/Badge), Motion Timings, Native View Transitions, Safe Deletion/Undo/Hold-Ring/Danger Zone, Swipe & Voice Touch Gestures.
4. **Layouts, Tables, SaaS/Trust Archetypes, Fonts, Icons & I18N (#55–#60, #65–#73):** Context-Chunked Multi-Step Forms, URL State & Scroll Restoration, 3-Preset Table Density (40/48/56px), Dashboard Table Pinning/Dashes/Truncation/Hover Actions + Mobile Container-Query Cards, One-Set One-Stroke Icons (Lucide locked for Goploraa) + Library Matrix, Quota 80/90/100% Meters, Two-Section Share/Permissions Dialog, Next-Charge Billing Page, Revolut Trust Pattern, Vercel Calm Dashboard, Anti-AI Font Selection & Library Knowledge, I18N +30% Expansion / `Intl` / Selective RTL Mirroring, Notion Blank-Page Empty State & Onboarding, Airbnb/Raycast/Stripe/Kanban/Multiplayer/Embedded AI/Anti-AI Login Archetypes.
5. **Media Pipeline — Images & Video (#74–#96):** WebP Default, AVIF Desktop Hero, JPG Fallback + Mandatory `1280x720` JPG OG, PNG Non-Photo Only, SVG Vector Only, GIF Banned, Exact Pixel & KB Budgets, Responsive `srcset`, Quality & EXIF Strip, Lazy Load + Zero CLS, 15+ Char Place-Specific Alt, Hero Match Gate, WebM VP9+Opus Default, MP4 H.264+AAC iOS Fallback, AV1 Long-Form Only, Video Size Caps, WebP Poster/Thumbnail, Muted Playsinline Autoplay Rules, Preload Limits, Mandatory SRT/VTT Captions, Exact `cwebp`/`ffmpeg` Commands, Full Image & Video Media Audit Checklist.
6. **Audit Output & 9 Commands (#97–#98):** Standardized `PASS / FIX / BLOCK` report (`BLOCK -> FIX -> POLISH`, Current vs Required, Exact Fix, Before/After Code Diff, Tokens to Add) + `/ux-audit`, `/ux-audit mobile|web|responsive|landing`, `/ux-restyle`, `/ux-input`, `/ux-table`, `/ux-billing`, `/ux-empty`, `/ux-media`, `/ux-media convert`.
7. **Discover + Journal Integration (#99–#110):**
   - **#99 Discover Eligibility Audit** · **#100 Hero Match Gate** · **#101 Journal Card Audit** · **#102 Journal Feed Curation Audit** · **#103 Answer-First Title Audit** · **#104 Itinerary Inclusion Audit (Rule 39)** · **#105 Author E-E-A-T UI Audit** · **#106 Discover Performance Audit** · **#107 Volume & Freshness Audit** · **#108 Journal Publish UX Gate (Rule 41 Reverse)** · **#109 Shared Thresholds — One Truth** · **#110 Cross-Skill Router**.
8. **Product UX Governance, Auto-Sync Skeletons & Clean Copy (#111–#114):**
   - **#111 Invisible Scrollbar — Intentional:** Hidden scrollbar is PASS when wheel/touch/drag/keyboard scrolling works and horizontal rails expose fade/peek/dots scroll affordance; FAIL only if scroll is trapped or a horizontal rail gives zero visual hint. Never recommend restoring visible desktop scrollbars.
   - **#112 Dark Mode Optional, Light Default Always:** Light Mode always default regardless of OS `prefers-color-scheme`; Dark Mode only when toggled by user or explicitly instructed (no dark mode = PASS); full warm-charcoal `#11100F` / `#1C1917` spec if toggle is added later.
   - **#113 Skeleton Must Mirror Current Card & Layout (Same-PR Rule):** Every card, page, or table layout change MUST update its matching skeleton in the same PR/commit (Journal card `800x450` `aspect-video`, Featured card, Destination card, Itinerary card, Article Verdict + Rule 39 Itinerary Box, `/trip-cost-index` split mobile `<700px` card vs desktop table skeleton), zero CLS, L->R shimmer, `prefers-reduced-motion`, `aria-hidden` + `aria-busy`, timeout-to-retry fallback.
   - **#114 Absolute Zero Dash Rule (Hard FAIL):** Zero em dashes (`—`), zero en dashes (`–`), and zero hyphens (`-`) in ANY visible UX/UI or article copy (hero, nav, buttons, cards, titles, `seoTitle`, `discoverTitle`, `og:title`, excerpts, verdicts, headings, body prose, compound words, tables, Rule 39 box, labels, errors, empty states, footer, alt text). Replace with colon, comma, period, `to` for ranges, and plain-word rewrites. Exceptions strictly functional (URLs/slugs, code/CSS/filenames/JSON keys, emails/IDs, negative numbers, legal proper names, echoed user search text).

## Directory Layout

- `SKILL.md` — Core router, mode auto-detection, Product Decision Overrides, Cross-Skill Router (#110), 9 commands, non-negotiable laws, and audit output format.
- `references/design_tokens_and_visual_craft.md` — Visual system, Goploraa brand token lock, optional dark mode (#112), gradients, typography, Lucide lock, borders, contrast.
- `references/interaction_and_components.md` — Interactive controls, form UX, motion timings, invisible scrollbars (#111), layout-mirroring skeletons (#113), notifications, undo/destruction, gestures.
- `references/layouts_tables_and_patterns.md` — Responsive grids, tables/density, containers, SaaS/fintech/AI/collab patterns, archetypes, i18n/RTL.
- `references/media_images_and_video.md` — Complete image & video optimization, Hero Match Gate, conversion CLI commands, and media audit checklist.
- `references/discover_and_journal_ui.md` — Complete specification for Features 99–110 (Google Discover, Journal cards/feed, Rule 39 itineraries, E-E-A-T, cross-skill router).
- `references/audit_rules_and_thresholds.json` — Single-source machine-readable thresholds (`v1.3.0`, 114 features), Goploraa tokens, Product Decision Overrides, Absolute Zero Dash rules, media budgets, and Discover caps.
