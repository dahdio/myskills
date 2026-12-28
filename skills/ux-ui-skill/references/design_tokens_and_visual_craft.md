# Design Tokens & Visual Craft Reference

Covers Features **#6–#34, #59–#60, #70–#71** and foundational visual engineering laws.

---

## 1. Five Core Token Pillars (Start From Wireframe, Never Hardcode)

Every visual value on screen comes from a semantic token, never typed ad-hoc by hand.

### Token 1 — Semantic Color Roles (#6)
Name colors by **job**, never by raw hex or hue:
- `background` (canvas base)
- `surface` (cards, panels, drawers)
- `text` (primary copy)
- `muted` (secondary labels, metadata)
- `border` (subtle separators, rest input outlines)
- `primary` (brand accent — action only)
- `success`, `warning`, `danger` (semantic feedback)
- Build a **9-shade primary scale** (dark to light) as a single source of truth.
- Swapping semantic roles gives light/dark mode for free without touching component files.

> **Goploraa Brand Token Lock:** When auditing or restyling **Goploraa**, ALWAYS evaluate against
> Goploraa's live palette and loaded fonts from `frontend/src/app/globals.css` (mirrored in
> `audit_rules_and_thresholds.json#goploraa_brand_tokens`) — `--bg-limestone` (`#F4EFEA`),
> `--surface-cream` (`#FAF7F4`), `--accent-terracotta` (`#C2410C` / hover `#9A3412`),
> `--accent-pine` (`#14532D`), `--text-charcoal` (`#1C1917`), `--text-umber` (`#57534E`),
> `--border-warm` (`#E7DFD6`), semantic emerald/amber/coral, and `--font-inter` / `--font-jakarta` /
> `--font-editorial`. Never overwrite Goploraa's identity with generic zinc or Geist palettes.

### Color Harmony & 60 / 30 / 10 Split (#21–#23)
- **60% Neutral** (`background`), **30% Secondary** (`surface` cards, sidebar), **10% Accent** (`primary`).
- If a third color gets equal visual weight, shrink it to 10% or drop it.
- **Accent Cap:** Primary accent sits on **at most 3 elements per screen** (the 1 primary CTA, active indicator, key link/number). More than 3 = confetti, nothing stands out.
- **Tint Your Grays (#22):** Mix ~`4%` of the accent hue into neutral grays so the UI feels intentionally warm or cool instead of dead pure gray.
- **Blur Test (#23):** Mentally or visually blur the screen — you must see **3 flat zones (60 / 30 / 10)**, never spotted confetti.
- **Palette Construction:** Choose monochromatic (1 hue, varied lightness), complementary (2 opposites for contrast), or analogous (3 neighbors for harmony).

### Token 2 — Spacing Scale & Spatial Rhythm (#7–#10)
- **Allowed Scale (4px/8px grid):** `4, 8, 16, 24, 32, 48, 64` (optional Golden Ratio `1.618` rhythm: `8, 13, 21, 34` ONLY if explicitly chosen as the entire system — never mix random numbers like `13, 15, 21` into an 8px scale).
- **Ban arbitrary values:** Zero `13px`, `15px`, `17px`, `21px` gaps on an 8px grid.
- **Max 3 spacing values per screen:** Tight (`8px`), Default (`16px`), Section (`32px`). Every extra invented gap reads as a mistake.
- **Proximity (Inside < Between) (#8):**
  - Label -> Field: `8px`
  - Inside a group / card: smaller gap (`8–16px`)
  - Group -> Group: `24px`
  - Section -> Section: `32–48px`
- **Padding Follows Type (#9):**
  - `16px` label/control -> `8–12px` padding
  - `48px` display title -> `32px` breathing room
  - Card upgrade rule: cramped `16px` padding + `8px` gap -> premium `32px` padding + `16px` gap.
- **3 Types of White Space:** Micro (inside buttons/controls), Macro (between sections), Active (deliberate large negative space guiding the eye to the focal point).
- **8px Grid Overlay Check (#10):** Every structural edge lands on an `8px` line.

### Token 3 — Modular Typography Scale (#11–#16)
- **One Fixed Ratio:** `1.25` (Major Third) -> **`16, 20, 25, 31, 39`** (or Golden Ratio `1.618` for editorial/hero landing pages: `16, 26, 42, 68`).
- **Max 4–5 sizes per screen.** Never place two sizes `1–2px` apart.
- **1.5x Hierarchy Rule (#12):** Heading must be **at least 1.5x** its body text (`24px+` heading over `16px` body; never `18px` over `16px`). On landing heroes, aim for `2x+` headline-to-body ratio.
- **Body Text Floor (#15):** Body paragraphs **never below `16px`** on the web. Smaller sizes (`12–14px`) are strictly for labels, captions, and dense table metadata—never multi-line paragraphs.
- **Dynamic Line Height (#13):** Line height shrinks as size grows:
  - Body (`16px`): `1.5`
  - Headings (`24–39px+`): `1.15–1.2` (1.5 on large headings makes lines drift apart).
- **Two Font Weights (#14):** Regular (`400`) for body + Semibold (`600`) for emphasis/headings (at most 3 if using a `300` caption or `800` hero display; never 5 scattered weights).
- **Tabular Figures (#16):** Always apply `font-variant-numeric: tabular-nums` to tables, balances, timers, invoices, counters, and prices so digits align vertically and never wobble when updated.

### Token 4 — Concentric Radius System (#17)
- **Scale by Component Size:** Small (`4px` badges/inputs/chips), Medium (`8px` buttons/cards), Large (`16px` modals/dialogs/sheets). Never slap `8px` on everything.
- **Concentric Formula:**
  - Inside nested container: `innerRadius = outerRadius - padding` (e.g., `12px` card - `8px` padding = `4px` inner element).
  - Selection / focus ring outside element: `outerRadius = innerRadius + gap` (e.g., `8px` element + `2px` offset = `10px` ring).
- **Pill (`9999px`) Shape Rule:** Strictly for **single-line elements** (chips, avatars, toggles, pills). Multi-line cards always use a numeric radius so corners don't swallow content.
- **Docked Edges:** A sheet docked to the bottom rounds top corners only (`bottom-left: 0; bottom-right: 0`). Touching a viewport edge = zero radius.
- **Card Images:** Edge-to-edge images are clipped by the card's `overflow: hidden`; inset images subtract padding (`cardRadius - padding`).

### Token 5 — Dual Tinted Shadows & Elevation Scale (#18–#19)
- **Never 1 Flat Shadow — Stack 2:**
  1. **Contact shadow (tight):** `0 1px 2px`
  2. **Lift shadow (wide):** `0 8px 24px`
- **Never Muddy Black 25%:** Tint shadows with the background/brand hue at ~`8%` opacity.
- **Consistent Top Light Source:** Always `x = 0`, positive `y` offset across the entire app so nothing appears lit by two suns.
- **Elevation Scale (#19):** Fixed tokens only (`--shadow-card`, `--shadow-dropdown`, `--shadow-modal`). Zero custom one-off box-shadows.
- **Dark Mode Override:** Shadows vanish on dark backgrounds — switch elevation to lighter surfaces + `1px` top/edge hairline (`rgba(255, 255, 255, 0.08)`).
- **Goploraa Product Override (Neumorphic `.neo-card`):** Tactile warm-sandstone `.neo-card` styling is an intentional Goploraa brand choice — do **NOT** flag it as `BLOCK` or `FIX` during audits (flag ONLY if contrast, keyboard focus ring, or CLS fails).

---

## 2. Optional Dark Mode Engineering — Light Default Always (#20, #112)

### Feature #112 — Light Default Always, Dark Mode Optional
- **Default = Light Mode ALWAYS**, even when the visitor's OS is set to dark. **Do NOT** auto-switch via `@media (prefers-color-scheme: dark)`.
- Dark mode is strictly opt-in: build or activate it **only** when a user-controlled UI toggle exists OR the user explicitly instructs dark mode.
- **Audit Verdict:** Shipping Light Mode only (no dark mode) is **`PASS`** — NEVER flag missing dark mode as `FIX` or `POLISH`, and do not recommend adding dark mode as required.
- **Why (Goploraa):** Travel photography, cost tables, and the Limestone/Cream editorial identity read clearest in light mode; forced OS dark mode would break brand warmth and hero readability.

### Spec When Dark Mode Toggle IS Built (#20 + #112)
Pure `#000000` background with `#FFFFFF` text is a terminal, not dark mode. If a dark toggle is added:
- **Toggle Persistence:** Default to **Light** on first visit; persist explicit user toggle choice in `localStorage`.
- **Warm Charcoal Canvas:** Start near black — warm charcoal **`#11100F`** for Goploraa (or `zinc-950` / `#09090B` for neutral apps), never `#000000`.
- **Elevation via Lightness:** Higher surfaces get progressively lighter (`#11100F` base -> **`#1C1917`** cards -> lighter popovers/modals).
- **Edge Hairline:** `1px solid rgba(255, 255, 255, 0.08)` (alpha-based, never hardcoded opaque gray, so it adapts automatically as surfaces lighten).
- **Text Opacity Tiers (Stops Halation/Vibration):**
  - Primary text: `87%` white (never harsh 100% pure white for long reading)
  - Secondary text: `60%` white
  - Disabled / hint text: `38%` white
- **Brand Accent Adjustment:** Lighten and slightly desaturate Terracotta / Pine accents on dark surfaces (never naive color inversion) while preserving **`>= 4.5:1`** text and **`>= 3:1`** border contrast.
- **Media on Dark:** Dim bright photography to `brightness(0.9)` (`90%`) to stop glare; supply dedicated dark-mode illustration variants rather than CSS `invert()`.

---

## 3. Premium Gradients & Glassmorphism (#24–#27)

### Gradients
1. **Interpolate in OKLCH (#24):** Use `linear-gradient(in oklch, ...)` so transitions (e.g. blue -> yellow) stay vivid instead of dropping into a muddy RGB gray middle.
2. **Controlled Route & Middle Stop (#25):** Stay within `60°` on the color wheel for smooth blending; for opposite/far hues, combine `in oklch` with a hand-picked **middle color stop**.
3. **Premium Angle & Mesh:** Prefer `135deg` over flat `0deg`/`90deg`; use multi-point **mesh gradients** for organic depth.
4. **Grain on Large Dark Gradients (#26):** Overlay subtle noise/grain (`2–4%` opacity) to eliminate visible color banding.
5. **Gradients Behind Text (#27):** Keep color stops close in lightness so contrast never fails across the gradient span.
6. **Gradient Text:** Headlines only; keep body text solid for readability.

### Glassmorphism (4-Property Recipe)
1. Semi-transparent fill (`rgba` at low opacity, e.g., `0.08–0.18` dark or `0.6–0.75` light)
2. `backdrop-filter: blur(12px–20px)`
3. Subtle light-catching `1px` border (`rgba(255, 255, 255, 0.12–0.2)`)
4. Soft lift `box-shadow` (in light mode)

---

## 4. Contrast, Robin Williams Difference & Borderless Discipline (#28–#34)

### WCAG Contrast Audit (#28)
- **Body text:** `>= 4.5:1`
- **Placeholder text:** `>= 4.5:1` (still text!)
- **Large text (`>= 24px` regular or `>= 19px` bold):** `>= 3:1`
- **UI icons & input borders at rest:** `>= 3:1`
- **Solid Grays Over Semi-Transparent Black:** Use solid calibrated grays instead of `rgba(0,0,0,0.5)` because alpha contrast shifts unpredictably across surfaces.
- **Text Over Imagery:** Add a dark gradient scrim and measure contrast against the **brightest spot** behind the text.
- **Exemptions Only:** Truly disabled controls and brand logos.

### Robin Williams Difference Audit (#29)
> *"If two things are not the same, make them very different."*
- Any difference under ~`10%` reads as a sloppy mistake or printing fault:
  - Headings vs body: `>= 1.5x` (`24px` vs `16px`, never `18px` vs `16px`).
  - Two grays: either identical or `>= 15` lightness points apart.
  - Two gaps: either equal or `2x` apart (`8px` vs `16px`, never `12px` next to `14px`).
  - Every scale gets 3–4 clearly distinct levels (`sm`, `md`, `lg`) with nothing muddy in between.

### Borderless Discipline (#30–#34)
1. **Space Before Lines (#30):** Replace borders between groups with `24px` whitespace or a subtle surface shift (`zinc-900` panel on `zinc-950` canvas).
2. **One Divider Per Level:** Never combine a card bottom border + a row divider on the last row (double edge).
3. **Subtle Hairlines (#31):** Necessary dividers stay at `6–8%` opacity (`rgba(255,255,255,0.08)` dark / `rgba(0,0,0,0.06)` light).
4. **Inset Row Dividers (#32):** In lists with leading icons/avatars, indent row dividers so they start at the **text column**, letting icons align cleanly as one unbroken vertical rail.
5. **Tables — Horizontal Only (#33):** Keep subtle horizontal row lines; drop vertical column borders (aligned data separates itself).
6. **Save Borders for State (#34):** When chrome is borderless, a `2px` focus or selection border communicates state immediately.
7. **Mandatory Exception — Text Inputs:** Inputs ALWAYS keep a visible rest border at `>= 3:1` contrast (never 8%) so users recognize them as clickable fields.

---

## 5. Anti-AI-Slop Typography & Icon Systems (#59–#60, #70–#71)

### Font Selection Knowledge (#70–#71)
Never leave a generated default stack unexamined; load the chosen webfont properly (`next/font` or preloaded WOFF2) so visitors never hit fallback surprise. Match the font's voice to the product world and verify `tabular-nums`:
- **Inter:** Safe, complete weights + tabular figures, but heavily overused — signals generic template unless paired with strong custom visual direction.
- **Geist (+ Geist Mono):** Tighter, crisp, technical; ideal for developer tools, dashboards, SaaS where IDs/hashes/code sit alongside UI copy.
- **IBM Plex Sans:** High legibility & distinct letterforms at small sizes; excels in dense enterprise data tables.
- **Manrope:** Rounder, warmer, softer numerals; suits consumer, travel, budgeting, wellness, and fitness apps.
- **Satoshi:** Geometric, editorial/premium landing pages (free commercial use on Fontshare; respect redistribution license).

### Icon System Rules (#59–#60)
- **One Set, One Stroke Weight:** Mixing icon libraries is the #1 visual tell of a cheap UI. Pick **either `1.5px` or `2px`** across the entire product and match stroke weight to font weight.
- **Optical > Geometric Alignment:** A `16px` glyph lives inside a `20px` bounding box; shift directional arrows and play triangles `1px` toward their pointing direction.
- **Sizes Locked to Type Scale:** `16px` icon beside `14px` text, `20px` beside `16px` text, `24px` beside headings. Never random `18px`.
- **Color Discipline:** Icons inherit text color, not brand accent — `muted` secondary gray at rest, full `text` color on hover, `primary` accent **only** when active/selected. Never 10 colored icons shouting at once.
- **Outline vs Filled:** Never mix outline and filled icons randomly; filled means **selected/active state** only (e.g., outline star -> filled star).
- **Icon Library Matrix (#60):**
  - **Lucide (Goploraa Locked Default):** Clean `2px` stroke — **Product Decision Override:** Lucide is locked for Goploraa for now; audit sizes (`16 / 20 / 24px`) and text-inherited coloring, and do **NOT** require switching to Phosphor.
  - **Phosphor:** 6 weights (`Thin` -> `Duotone`); use `Regular` in app UI and `Duotone` on landing pages from one unified family.
  - **Heroicons:** Tailwind team (~300 clean icons in `outline`, `solid`, `mini`).
  - **Tabler:** 5,000+ icons — widest catalog for specialized domains (logistics, travel niches, tools).
  - **Iconoir:** Lighter editorial stroke — great for calm reading, journal, and notes interfaces.
