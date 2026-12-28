# Interaction, Form Controls, Motion & Micro-UX Reference

Covers Features **#35–#54, #61–#64** plus complete interactive systems (Context Menus, Tabs,
Validation Timing, Deletion/Undo, File Uploads, Passwords, Star Ratings, Credit Cards, Tooltips,
Motion Timings, View Transitions, Optimistic UI, Skeletons, and Touch Gestures).

---

## 1. Text Inputs & Form Validation (#35–#42)

### Six Rules of the Perfect Input
1. **Label Outside Above Field (#35):** Never rely on placeholder-as-label (it vanishes on the first keystroke). Keep labels visible above fields in a single-column flow.
2. **Height & Anti-Zoom Font Floor (#36):** Min height `44px` web / `52–56px` mobile. Input text **`>= 16px`** always — below `16px`, iOS Safari auto-zooms the viewport on focus and breaks layout.
3. **Visible Rest Border (#37):** At rest, border contrast **`>= 3:1`** against background so the field looks interactive, not plain text.
4. **Unmistakable Focus Ring (#38):** On focus, render a **`2px` accent focus ring with offset** (`outerRadius = inputRadius + offset`). Never rely on subtle border shade change alone, and never ship `outline: none`.
5. **Errors & Validation Timing (#39–#40):**
   - Never validate submit-only (blind 10-field wall of red) AND never validate on every initial keystroke (cruel mid-word screaming).
   - **Validate on Blur:** Wait until the user leaves the field, then show error **under the field with an icon** + red border. Red means *done and wrong*, not *unfinished*.
   - **Live-Clear Once Invalid:** Once a field is flagged invalid, switch THAT field to live validation so the error clears the instant the user fixes it — never force re-submit to prove forgiveness.
   - **Positive Confirmation:** Confirm valid high-stakes fields (e.g., username, email, password rules) with a subtle green check so effort gets feedback.
6. **Smart Caret, Paste Cleaning & Native Hints (#41–#42):**
   - **Never reject what you can clean:** Strip pasted dashes, spaces, or symbols automatically and reformat. Display the human mask; store the raw value underneath.
   - Preserve caret position when inserting formatting characters.
   - Always set semantic `type`, `inputmode`, and `autocomplete` (`email`, `tel`, `name`, `one-time-code`, `cc-number`, etc.) so mobile shows the right keyboard and autofill works.

### Credit Card & Masked Inputs
- Group digits live `4-4-4-4` as typed.
- Detect card brand from the leading digits (`4` = Visa, `5` = Mastercard, etc.) and show the brand logo inside the field immediately before validation ever fires.
- Validate on blur, clean pasted dashes, preserve caret, store raw digits.

### Password UX & Strength
- **Strength = Entropy (Length > Arbitrary Symbol Checkboxes):** Never hide requirements until submit.
- Show a live requirement checklist ticking green as the user types + a live strength meter coaching in real time (red weak -> growing bar -> strong).
- Provide a show/hide **eye toggle** and **NEVER block paste** (password managers generate stronger passwords than humans).
- Offer 1-tap strong password generation where appropriate.

---

## 2. Buttons (#43–#48)

Every button has 5 anatomy layers: shadow, fill, border, label, and focus ring.
1. **Tap Target (#43):** Minimum **`44px` tall on web, `48px` on mobile** — expand invisible hit area even if the visual button/icon is smaller (`20px` icon inside `44–48px` hit box).
2. **Action-Specific Label (#44):** Name the exact action (`Create workspace`, `Delete project`, `Send invoice`), never vague `Submit` or `OK`.
3. **One Primary Button Per Screen (#45):** One solid primary CTA; secondary/Cancel actions go ghost or subtle outline so the eye lands immediately.
4. **Width-Locked Loading State (#46):** Keep button width fixed while loading (zero layout jump), swap label for inline spinner, and ignore duplicate clicks.
5. **Keyboard Focus Ring (#47):** Visible focus ring for `:focus-visible`; never `outline: none`.
6. **Disabled Explains Why (#48):** Never show a silent grayed-out button. Provide an inline hint or accessible tooltip explaining what unlocks it (e.g., `"Name your workspace first"`).

---

## 3. Specialized Controls (#49–#54 & Micro-Widgets)

### OTP / Verification Codes (#49–#51)
- **Single String, 6 Visual Slots (#49):** Track **one string state** split across 6 slots (not 6 separate states).
- Pasting a 6-digit code strips spaces and fills all 6 boxes in one shot.
- Typing a digit auto-advances focus; `Backspace` on an empty slot jumps back and clears the previous slot.
- Mobile: `inputmode="numeric"` + `autocomplete="one-time-code"` for instant SMS autofill.
- **Resend Cooldown (#50):** Lock the `Resend code` action behind a **`30s` countdown timer** so users cannot hammer it and rate-limit themselves.
- **Instant Feedback (#51):** Wrong code triggers horizontal shake + clears + refocuses slot 1; right code locks all slots green immediately. Never fail silently.

### Sliders & Range Controls (#52)
- Extend the pointer/touch hit area far past the `4px` visual track — the **entire row** responds to drag.
- Fill the active track left of the thumb so value reads at a glance.
- Snap to discrete steps for finite domains (volume, ratings, price tiers).
- Float an exact value tooltip above the thumb while dragging, then fade out on release.
- Single thumb = point; dual thumbs = min/max range in one control.
- Keyboard: `Arrow` keys nudge 1 step; `Home` / `End` jump to min / max.

### Dropdowns & Comboboxes (#53)
- Obvious trigger: caret chevron, hover state, `>= 44px` hit target.
- **Edge Flip:** Measure viewport space before opening; flip upward when near bottom.
- **Keyboard Required:** `ArrowUp/Down` move, `Enter` select, `Escape` close.
- **Scale Thresholds:** `> 10` items -> add search filtering; `> 100` items -> virtualize the list.
- **Speed:** Open/close animation **`< 150ms`**.

### Toggles / Switches (#54)
- **Anchored Proportions:** `railWidth = knobDiameter * 2`; `padding = knobRadius`.
- **Morph, Don't Snap:** Animate 4 properties together in **`250ms ease-out`**: rail color, knob slide, knob shadow, and label cross-fade.
- **Full Accessibility:** `role="switch"`, `aria-checked`, `Spacebar` toggles, visible focus ring, screen reader announces state.
- **Optimistic Server Sync:** Flip immediately on tap, show subtle spinner inside the knob if async, roll back cleanly if the server rejects.

### Star Ratings
- **Separate Preview vs Selection Layers:** Hover previews candidate stars without mutating committed selection; moving cursor away snaps cleanly back (zero flicker).
- **Honest Fractions:** Render true averages (e.g., `4.4`) with a clipped fractional star — never lie by rounding `4.4` up to 5 full stars.
- **Micro-Delight:** Fill selected stars left-to-right with a **`30ms` stagger** per star.
- **Pairing:** Discrete stars for rating input; continuous progress ring/arc for instant summary scanning.

### Tabs System
- **Sliding Underline:** Active indicator slides with spring physics matching content width (never teleports); fade slow-in / fast-out.
- **Overflow (8+ Tabs):** Never wrap tabs to a second line — scroll horizontally with edge fade gradients and desktop chevron scroll buttons.
- **Keyboard:** `ArrowLeft/Right` move tabs, `Home` first, `End` last, `Tab` exits tablist to next focusable group. Focus ring and active state never share the same color.
- **Mobile Collapse:** `< 5` tabs -> segmented control; `>= 5` tabs -> bottom sheet picker. Never blindly shrink desktop tabs.
- **Content Switch:** Fade out -> `80ms` pause -> fade in, with matched container height to prevent layout shift.

### Context Menus
- **Viewport Clamping:** Measure before opening; flip up if no room below, mirror left if no room right — always anchored to cursor and fully inside viewport.
- **Grouped by Intent:** Never 12 flat actions; group semantically with dividers (e.g., Rename + Duplicate | Share + Copy Link | Delete isolated alone at bottom in red).
- **Submenu Hover Intent:** Draw an invisible safe triangle from cursor to submenu edge so diagonal mouse drift never kills the submenu.
- **Keyboard Power:** Arrow keys walk list, letter type-ahead jumps (`D` -> Duplicate), `Escape` closes **one submenu level** at a time.
- **Mobile Trigger:** Long-press opens the exact same grouped actions as a bottom sheet.

### Tooltips
1. **`300ms` hover delay** before showing (instant tooltips create cursor-flyby noise).
2. **Directional arrow tail** connecting tooltip to its trigger.
3. **Viewport edge flip** so text is never clipped.
4. **Dismiss everywhere:** `mouseleave`, `Escape`, `blur`, tap outside.
5. **Brevity cap:** Max **`300px` wide**, **1 sentence max** (a hint, never documentation).

---

## 4. Hick's Law & Fitts's Law Ergonomics (#61)

- **Hick's Law (Choice Overload):** Decision time grows with every doubling of equal choices. Keep **3–5 daily tools** visible (based on usage, not feature count); put **1 word under every icon**; give **1 action the accent**; hide rare actions behind `More`; group by job (e.g., `Edit` | `Adjust`); provide keyboard shortcuts for experts.
- **Fitts's Law (Target Distance & Size):** Time = function of size and distance. Make primary actions big and place them in the bottom thumb zone on mobile. Context menus, inline edit, and FABs reduce cursor travel distance to zero.

---

## 5. Deletion, Undo & Destructive Safety Language

- **Routine Deletes — Undo Over "Are You Sure?":** Modal confirmations train blind muscle-memory clicks. Execute immediately with a **soft-delete flag** (30 days in trash — *deletion is a state, not an event*) + **`5s` Undo toast** (or `10s` Gmail-style send delay). Support `Cmd/Ctrl+Z` undo stack for editor workflows.
- **Hold-to-Delete Micro-Confirmation:** `300ms` press-and-hold radial ring replaces a dialog; releasing early cancels safely.
- **Irreversible Destruction — Earned Friction:**
  - Never `"Are you sure? Yes"`. Name the exact verb: **`Delete project`** vs **`Keep project`**.
  - **Geography & Muscle Memory:** Destructive buttons never sit in the primary confirm position. Quarantine in a red-bordered **Danger Zone** at the bottom of the page.
  - **Type-to-Confirm:** Require typing the exact repo/project name; button stays disabled until exact match.
  - **Scheduled Cooldown:** For account/workspace wipe, schedule deletion with a **14-day cancel window**.
- **Red Is a Budget:** Spend red strictly on destructive or critical error states. A red `Log out` button cries wolf and numbs users to real danger.

---

## 6. Loading, Optimistic UI, Errors & Notifications (#62–#64)

### Loading Decision System (#63)
| Wait Duration & Knowledge | Required Pattern | Rules |
| :--- | :--- | :--- |
| **`< 300ms`** | **Show nothing** | A brief spinner/skeleton flash reads as a visual bug. |
| **`> 300ms`, known layout** | **Content-matched Skeleton** | Circle for avatar, short bar for name, long lines for copy; shimmer **left-to-right** (reading direction); exact height/slot reservation (**zero CLS**). |
| **`< 3s`, unknown duration** | **Inline Spinner** | Short local actions only — **never** for full-page loads. |
| **`> 3s`, known percentage** | **Progress Bar** | Show exact **`%` + estimated time remaining** (uploads, installs, exports). |
| **`99%` success mutations** | **Optimistic UI (#62)** | Update UI in **1 frame** on tap, sync in background; mark new records pending at **`60%` opacity**; queue offline taps & retry quietly; on final failure roll back with **short shake + error toast** (never silent). **NEVER** use optimistic UI for payments, transfers, or irreversible deletes. |

### Feature #113 — Skeleton Must Mirror Current Card & Layout (Same-PR Auto-Update Rule)
Every time UX/UI changes a card, section, or responsive table layout, its corresponding skeleton
MUST be updated in the **same PR / same commit**. A skeleton is never a separate frozen design.

- **Exact Goploraa Mirror Contract:**
  - **Journal Grid Card:** `800x450` `aspect-video` (`16:9`) media slot, 2-line title bar, 2-line excerpt bar, pillar pill, `Read` pill position, `16px` mobile / `24px` desktop card padding, concentric radii.
  - **Featured Journal Card:** Larger hero media container + title + verdict bullet bars matching the final split layout.
  - **Destination Card:** Image slot + place name + daily cost badge + best month row.
  - **Itinerary Card / Page:** Route summary strip + day blocks + cost table rows.
  - **Journal Article Page:** Header + hero (`16:9`) + 60-Second Verdict box + **Rule 39 Itinerary Box positioned directly under the verdict**.
  - **`/trip-cost-index`:** Separate responsive skeletons — stacked card skeleton below `< 700px` mobile vs table row skeleton at `>= 700px` desktop.
- **Mandatory Skeleton Quality & A11y Rules:**
  - Final shape = exact loaded shape; final height = exact loaded height (**`CLS = 0.0`** when data lands).
  - Left-to-right shimmer (`prefers-reduced-motion: reduce` turns shimmer animation off to static fill).
  - Skeleton placeholder nodes carry `aria-hidden="true"`; wrapping loading container sets `aria-busy="true"` + `role="status"`; zero dummy text exposed to screen readers.
  - Enforce a maximum loading timeout that transitions cleanly into an error or empty state with a `Retry` button (never infinite shimmer).
- **Hard FAIL Triggers:** Card layout changed while skeleton kept old shape (e.g., `h-48` skeleton vs `aspect-video` card), skeleton missing Rule 39 itinerary box, `CLS > 0` jump on hydration, or shimmer ignoring `prefers-reduced-motion`.

### File Upload & Drop Zone Flow
- **3 Pre-Drop Signals:** Border glow, copy shift, highlighted drop surface on drag-over.
- **Honest Progress:** Exact `%` + time left (never vague spinner).
- **Resilient Failure:** Upload dies at `90%` -> keep file loaded with **1-tap inline retry/resume** (never restart from scratch).
- **Visual Proof:** Thumbnail + file type + file size (filename alone is not feedback).
- **Multi-File Isolation:** 10 files = 10 independent progress bars and retries; 1 failure never blocks the other 9.

### Error States (5 Fixes)
1. **Type the error first:** `validation` | `network` | `server` | `permission` — each uses its own visual pattern (never a 500 modal for a typo).
2. **Always provide a way out:** `Retry`, `Refresh`, `Edit`, or `Contact support` — zero dead ends.
3. **Severity picks surface:** Inline (recoverable) -> Toast (transient) -> Modal (blocking last resort).
4. **Human copy:** `"Lost connection. Reconnecting in 5 seconds."` instead of `"An error occurred (503)"`.
5. **Prevent 80% early** via blur/inline validation.

### Notifications — 4 Volumes (#64)
Pick surface by **severity**, never habit:
1. **Toast (Low/Transient — e.g., "Message sent", "Archived — Undo"):**
   - **Position:** Desktop **bottom-right**, Mobile **top** — **NEVER center** (blocks active work).
   - **Timing:** Info `4s`, Warning `7s`, Error **persists until acknowledged** (a fixed timer for errors is a bug).
   - **Stacking:** Max **`3` visible**; new pushes old with spring physics (`damping: 20, stiffness: 180`).
   - **Escape:** Close button + mobile swipe + pause timer on hover.
   - **Colorblind-Safe:** Icon + **left border accent color** (background tint alone fails ~6% of users).
2. **Banner (Medium/Persistent — e.g., "Server degraded", "Card expiring"):** Full top width; stays until dismissed (`X`) or resolved.
3. **Modal (High/Blocking — e.g., "Card declined", irreversible delete, security):** Demands an explicit choice before proceeding.
4. **Badge (Ambient — e.g., "3 unread comments"):** Sits quietly until cleared.

---

## 7. Motion Timings, View Transitions & Touch Gestures

### Motion Duration & Easing System
- **Micro-feedback (press, hover, toggle):** **`< 100ms`** (slower feels laggy).
- **Entrances (modals, panels, page transitions):** **`200–300ms`** with **`ease-out`** (faster feels abrupt, slower feels heavy; **max `300ms`** for interactive motion).
- **Exits:** **`150–200ms`** with **`ease-in`** — always snappier than entrances (user already decided).
- **Attention cues (error wiggle, alert bounce):** **`500–800ms`** with spring/bounce.
- **List item stagger:** **`50ms` per item** (not `30ms`, not `100ms`).
- Always respect `prefers-reduced-motion: reduce`.

### Native View Transitions API (Zero-Library Morphs)
- **Card -> Page Morph:** Give card image & destination hero the same `view-transition-name` and wrap SPA DOM updates in `document.startViewTransition(...)`.
- **List Reorder / Filter / Sort:** Unique `view-transition-name` per item (duplicate names cancel the transition).
- **Theme Toggle Spread:** Animate `clip-path: circle(...)` on `::view-transition-new(root)` expanding from the clicked button coordinates.
- **Button -> Dialog Morph:** Transfer `view-transition-name` from trigger button to opened dialog.
- **MPA Cross-Document:** `@view-transition { navigation: auto; }` on both pages (degrades cleanly to instant swap where unsupported).

### Mobile Touch & Pointer Engineering
- **No Sticky Hover:** Wrap hover styles in `@media (hover: hover)` and enlarge touch targets with `@media (pointer: coarse)`. Hover reveals extras, **never** primary actions.
- **Swipe Actions:**
  - Two thresholds: short pull reveals action buttons; deeper pull crosses commit line (rubber-band resistance -> icon pop + haptic beat -> fires on release).
  - Direction language: **Right = safe** (archive, mark read); **Left = destructive** (delete).
  - Discoverability: Peek the first row briefly on first launch so invisible gestures are taught once.
  - Safety net: Full-swipe delete pairs with a `5s` Undo toast.
- **Voice Recording Gesture:** Hold mic -> immediate timer + button swell past thumb; slide left past threshold -> trash cancel; slide up -> hands-free lock with explicit Stop button; live waveform reveals muted mic immediately; playback bubble shows duration + scrubbable waveform + speed toggle.

---

## 8. Invisible Scrollbars — Intentional Product Choice (#111)

`html, body { scrollbar-width: none; }` and `::-webkit-scrollbar { display: none; }` are
**intentional editorial styling** — never recommend restoring visible desktop scrollbars.

- **PASS Conditions:**
  1. Scrolling still works cleanly via mouse wheel, trackpad, touch drag, and keyboard (`ArrowUp/Down/Left/Right`, `PageDown/Up`, `Space`).
  2. Focus remains visibly scrolled into view when tabbing to off-screen elements.
  3. Horizontal scrollable rails/carousels include a clear **scroll affordance hint**: right/left edge fade gradient, peeking next card (`min-w-[86%]`), shadow edge, or pagination dots.
  4. Zero content is trapped or unreachable.
- **FAIL Triggers (Flag ONLY These):**
  - Scroll is locked or trapped (`overflow: hidden` blocking content).
  - A horizontal rail or wide container hides its scrollbar with **zero visual hint** that more items exist off-screen.
- **Table Exception:** `/trip-cost-index` (`1050px` wide table scrolling horizontally on mobile) remains a **BLOCK** — not because the scrollbar is hidden, but because data tables under `700px` must restructure into stacked cards (and a hidden scrollbar compounds the discoverability bug).

---

## 9. Absolute Zero Dash Rule in All Visible Copy (#114 — HARD BLOCK)

**ZERO em dashes (`—`), ZERO en dashes (`–`), and ZERO hyphens (`-`) anywhere in visible copy.**
No warning tier — every violation is a **HARD FAIL / BLOCK** across both `ux-ui-skill` audits
and `goploraa-journal-desk` Rule 41 publish validation.

### Full Scope
Applies to ALL user-visible strings:
- Hero headlines & subcopy, navigation links, buttons, chips/pills, badges, tooltips, labels
- Card titles & excerpts, page `<title>`, `og:title`, `seoTitle`, `discoverTitle`, H1–H4 headings
- 60 second verdict box, `verdictSummary`, `verdictBullets`, Rule 39 Itinerary Box, FAQ Q&A
- Article body prose **including compound words**
- Data tables (headers, cells, empty cells — use `"None"` or `"N/A"`, never `—`)
- Form errors, empty states, notifications/toasts, footer links & copyright copy, and image `alt` text

### Required Natural Replacements (Rewrite Cleanly — Never Break Grammar)
1. **Colon (`:`)** for label + value (`Cost per day: $92`)
2. **Comma (`,`)** for a natural pause inside a sentence
3. **Period (`.`)** to split into two crisp short sentences
4. **Word `to`** for ranges (`$80 to $110`, `Day 1 to Day 3`, `3 to 5 days`, `May to September`)
5. **Word `and`** (or `/` with spaces only where clean) for pairings (`David H. and Elena R.`)
6. **Plain-word compound rewrites:**
   - `well-known` -> `well known`
   - `follow-up` -> `follow up`
   - `check-in` -> `check in`
   - `power-bank` -> `power bank`
   - `60-second verdict` -> `60 second verdict`
   - `mid-range` -> `midrange`
   - `3-day` / `5-day` -> `3 day` / `5 day`
   - `real-cost` -> `real cost per day`

### Strictly Functional Exceptions ONLY (Do Not Break Code or Real Data)
1. **URLs and slugs:** `/itinerary/bolivia-3-days`, `https://images.goploraa.com/...`
2. **Code, CSS classes, file names, JSON keys, data attributes:** `min-h-12`, `data-no-capitalize`, `hero_image_url`
3. **Email addresses and technical IDs:** `hello@goploraa.com`, `G-Y7R821XE30`
4. **Negative numbers and math minus:** `-5°C`, `-$12`
5. **Legal hyphenated proper names:** `Timor-Leste`, `Guinea-Bissau`, `Baden-Baden`, `Saint-Tropez`, `Aix-en-Provence`, `Shah-i-Zinda`, `Gur-e-Amir`, `Lyabi-Hauz`, `Al-Ahli`, `Al-Nassr`, `Rolls-Royce`
6. **Exact user-typed search query echoed back verbatim**

### Audit & Bulk-Rewrite Discipline
- Every violation reports exact **file**, **line**, **current copy**, and a **grammatically natural rewrite suggestion**.
- Skeleton placeholders carry no copy, so they never trigger #114, but final hydrated card/page copy MUST pass.
- For legacy corpora (e.g., 190+ existing articles), **audit counts first**, fix UI templates, titles, and cards first, then rewrite historical articles in controlled batches of ~12 with real editorial review (never blind regex search-and-replace).
