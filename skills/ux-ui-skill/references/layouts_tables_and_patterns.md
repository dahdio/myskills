# Layouts, Tables, Containers, SaaS Patterns & I18N Reference

Covers Features **#1–#5, #55–#58, #65–#69, #72–#73** plus Responsive Architecture, Tables/Density,
Containers (Modal/Sheet/Drawer), Multi-Step Forms, Date Pickers, Search, Settings, Billing, Quota,
Permissions, Kanban, Multiplayer, Embedded AI, Success/Empty/Onboarding, Signature Archetypes, and
I18N/RTL.

---

## 1. Responsive Grids, Viewport & Safe Areas (#1–#5)

- **Mandatory Viewport Meta Tag:** `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">` so mobile browsers never auto-shrink desktop layouts.
- **Content-Driven Breakpoints:** Set breakpoints where the content actually breaks — never hardcode for specific phone brands. Default baseline bands:
  - **Mobile (`< 768px`):** `4` columns, `16px` margins, 1 task at a time, bottom thumb-zone navigation (max 4 tabs + optional center action, labels always visible under icons), no sidebar, `48px` tap targets, `16px+` inputs, `padding-bottom: env(safe-area-inset-bottom)` on fixed bottom bars + bottom clearance under scrollable content so the last row is never covered.
  - **Tablet (`768–1024px`):** `8` columns, **never just a stretched phone** — show list + detail side-by-side and move navigation to a compact **side rail**.
  - **Desktop (`> 1024px`):** `12` columns, full sidebar (`240–280px`) + topbar + readable content cap (`max-width: 1280px`), `44px` targets, breadcrumbs for deep pages.
- **Grid as Ratio System:** Treat 12 columns as expressive ratios (`4+8` hierarchy, `6+6` equal, `3+9` sidebar focus) that reconfigure cleanly (`12 -> 6 -> 4 -> 1`). Choose gutters intentionally (`8px` technical/dense, `24px` balanced, `40px` editorial/luxury) and break the grid purposefully (full-bleed hero, margin-spanning pull quote) for contrast.
- **Narrow Card Number Protection:** Never allow big figures or currency amounts to wrap awkwardly (e.g., `+` stranded on line 1); enforce `whitespace-nowrap`, `tabular-nums`, and fluid font scaling.
- **Golden Ratio Split (Optional Editorial/Product Layout):** `61.8%` primary content / `38.2%` action or context rail.

---

## 2. Data Tables, Lists, Pagination & Density (#56–#58)

### Desktop Dashboard Table Rules (#58)
- **Alignment & Typography:** Text left-aligned; numbers **right-aligned** with `font-variant-numeric: tabular-nums` so every decimal/digit column aligns like a receipt.
- **Row Separation:** Subtle horizontal hairlines (`6–8%` opacity) + row hover highlight; drop vertical column borders. Use zebra striping **only** on very wide tables.
- **Pinning:** Pin the **first (identity) column** on horizontal scroll and pin the **header** on vertical scroll so row/column context never vanishes.
- **Empty Cells:** Display plain text `"N/A"` or `"None"` (never blank, never fake `0`, and never an em dash `—` per Feature #114 Absolute Zero Dash Rule).
- **Truncation:** Truncate long text with ellipsis + hover tooltip; **NEVER truncate numbers**.
- **Row Actions:** Reveal on row hover/focus on desktop; single **kebab menu** on touch. Never render 50 pencil icons across 50 rows.
- **Sorting:** Show sort direction arrow **only** on the active sorted column.

### 3-Preset Density System (#57)
- Density updates **3 properties simultaneously**: `row height`, `padding`, and `font size` (shrinking font alone leaves bloated empty air).
- Offer exactly **3 presets** (no slider):
  - **Dense / Compact:** `40px` row height (operations/power tables)
  - **Default:** `48px` row height
  - **Comfortable:** `56px` row height (review/reading/touch)
- Applies strictly to **tables and lists** — **NEVER forms** (cramped inputs hurt legibility and tap accuracy).
- Persist selection **per user AND per view** (e.g., dense invoices + comfortable inbox).
- **Pointer-Aware Default:** Touchscreen (`pointer: coarse`) defaults to **Comfortable**; mouse (`pointer: fine`) defaults to **Compact/Default**.

### Mobile Table Restructure (Container Query First)
- **Don't shrink or horizontal-scroll a 6-column table on mobile.**
- Tie the switch to a **CSS Container Query** on the table (`< 700px` or `< 640px`), so the same component also adapts cleanly inside a desktop side panel!
- **Column Priority:** Keep the top 3 ranked by utility: **Identity**, **Value**, **State** (drop raw IDs first).
- **2-Line Stacked Card Anatomy:**
  - Top row: Name/Identity (left) + Amount/Value (top-right slot consistently across every card, `tabular-nums`, no label needed for currency).
  - Second row: Status + explicitly labeled ambiguous values (`Due Mar 4`, never bare `Mar 4`).
- **Drill-Down:** Tapping expands 2 extra fields inline, or opens a **bottom sheet** for the full record — never forces a full page navigation just to glance.
- Move column sorting into a dedicated sort control above the list.

### Pagination & URL State (#56)
- **Cursor > Offset:** Use cursor pagination (`after=id`) so newly inserted rows never cause offset drift / duplicate items.
- **Pattern Fit:** Numbered pages for jumping, `Load more` for controlled scanning, Infinite scroll for discovery feeds.
- **Truncation:** Never render 500 links — always keep first & last reachable (`1 ... 499 [500] 501 ... 1000`).
- **URL State & Scroll Restoration:** Store page/step/filters in the URL so refresh & share work; restore exact scroll row on Back navigation from detail views.

---

## 3. Containers: Modal vs Bottom Sheet vs Side Drawer

- **Core Decision Rule:** Does the user need the underlying page context?
  - **Yes** (editing address while checking order) -> **Sheet / Side Drawer** (keeps page visible).
  - **No — full stop required** (account deletion, payment failure) -> **Modal** (scrim blocks page).
- **Mobile Bottom Sheet Rules:**
  - Exactly **3 snap points:** `Peek` (summary), `Half` (form), `Full` (long content). Releasing between snap points springs to the nearest.
  - **Velocity-Aware Dismiss:** Read swipe **velocity**, not just distance (a quick flick closes from anywhere; a slow drag must cross 50%).
  - **Never stack two sheets:** Navigating deeper inside a sheet replaces its content in-place with a back arrow — one sheet, one swipe to dismiss.
- **Desktop Side Drawer:** Sheet transforms into a side drawer on desktop: **`min-width: 320px`**, **`max-width: 40%`** of viewport so the primary list stays readable beside it.

---

## 4. Multi-Step Forms, Date Pickers & 5-Part Search (#55)

### Multi-Step Form Chunking (#55)
- Replace 12-field walls with **4 context-grouped steps** (~3 fields per chunk: `Personal -> Shipping -> Payment -> Review`). Never split arbitrarily by field count.
- Display clear progress (pick one: linear bar, numbered dots, or step labels) so the finish feels close.
- **Validate inside each step** and block `Next` inline — never let a Step 1 email error surface on Step 4.
- **Persist state on every step change** (survives Back button AND page refresh — lose form data once, lose the user forever).

### Date Range Pickers
- **Presets cover 90%:** `Today`, `Yesterday`, `Last 7 days`, `Last 30 days`, `Last quarter` + `Custom range`.
- **Custom Interaction:** Click start -> hover live preview -> click end -> drag range edges to refine.
- **Desktop Layout:** Show **2 months side-by-side** (3 on widescreens) because ranges cross month boundaries.
- **Keyboard:** Arrows move day, direct date typing supported, `Enter` validates, `Escape` closes, `PageUp/Down` jumps month, `Shift+PageUp/Down` jumps year.
- **Mobile:** Full-screen vertical scrolling sheet (never cramped popover), `Today` pinned at top, large `Confirm` button at bottom.

### 5-Part Search System
1. **Onboarding Placeholder:** Explain searchable attributes (`"Search by name, SKU, or brand"`), never bare `"Search"`.
2. **Non-Empty Focus State:** Show recent searches / nearby items immediately on focus for 1-tap start.
3. **Ranked Autocomplete:** Rank by clicks/popularity (not alphabetical), tag each option with a category badge; **3 sharp results beat 10 noisy ones**.
4. **Full Keyboard Access:** `ArrowUp/Down`, `Enter`, `Escape`, always-visible focus ring.
5. **Helpful Zero-Results:** Never a dead end — offer spelling alternatives, popular searches, or category jumps.

---

## 5. SaaS, Fintech, Collab & Embedded AI Patterns (#65–#69)

### Quota & Usage Limits (#65)
- **3 Explicit Thresholds:** `80%` (informational/amber), `90–95%` (urgent warning), `100%` (limit reached) — each with its own semantic color and plain sentence.
- **Reset Date Adjacent:** Always print reset date directly next to the meter (`"8,000 / 10,000 requests — resets on the 1st"`).
- **Soft vs Hard Label:** Explicitly state whether the limit is **soft** (overage allowed) or **hard** (blocks action).
- **Inline Upgrade CTA:** Place `Upgrade` inline right beside the usage meter — never ambush users with a mid-task popup modal.
- **Graceful Partial Disable:** At 100%, disable **only** the quota-bound action (e.g., exports pause while dashboard and settings keep working).

### Share & Permissions Dialog (#66)
- **Strict Two-Section Split:** `People invited` on top, `Anyone with the link` below — never mix them in one list.
- **Role Controls & Owner Lock:** Per-person role dropdown (`Viewer`, `Commenter`, `Editor`); lock the Owner row so the last owner can never be removed.
- **Primary CTA = `Copy link`:** Most shares are link pastes, not email invitations.
- **Pending Invites:** Distinct state with dashed avatar, `Pending` badge, and `Resend` action — never disguised as active members.
- **Security Signal:** Flipping Link Access to `Anyone with the link` turns that row **amber** and states explicitly who can open it.

### Billing Page (#67)
- **Top Hero = Next Charge:** Next charge **amount + date** sit at the very top, above plan name.
- **Proactive Card Expiry:** Show an inline warning beside a card expiring next month so users update it before failure.
- **Date-First Invoices:** Columns ordered `Date | Amount | Status pill | Download icon`, with `Invoice ID` pushed to the end.
- **Proration Transparency:** When switching plans, show the exact **prorated charge today** directly above the `Confirm` button.
- **Calm Cancel:** Place `Cancel subscription` at the bottom as a plain text link — easy to find, never a screaming red alarm.

### Settings Architecture
- Match save model to blast radius: low-risk toggles apply instantly; identity/account fields require an explicit Save/Cancel bar.
- Group by task (Payments, Billing, Team) and tuck advanced options behind 1 click.
- Include a settings search bar that highlights matches and shows breadcrumb paths.
- Show an override indicator dot + 1-click reset on modified settings.
- Quarantine destructive actions in a bottom red-bordered **Danger Zone** with type-to-confirm.

### Kanban Boards
- Drag preview lifts with shadow + **`3°` tilt**.
- Drop placeholder matches exact card height (column opens once, zero jumping).
- WIP limits live in the column header and turn **amber** when hit.
- Collapse completed/inactive columns into vertical labeled strips with counts (`Done 42`) — horizontal scrolling means the board is lost.
- Use **swimlanes** (by team/priority) before creating a second board.

### Multiplayer & Real-Time Canvas
- Smooth `60fps` client interpolation from `10Hz` server cursor packets.
- Deterministic user color hashed from user ID (consistent across sessions).
- Stacked room presence avatars: `3` visible + `+N` overflow counter.
- Selection lock glowing in the active editor's color prevents conflicting edits.
- Clicking an avatar enters follow-viewport mode (live pans & zooms).

### Embedded Product AI (Non-Chat Patterns)
1. **Ghost Text:** `Tab` accepts; continuing to type dismisses effortlessly (0 clicks to ignore, no Accept button).
2. **In-Place Streaming + Stop:** Always provide a `Stop` button that preserves generated partial text.
3. **Non-Destructive Regenerate:** Keep history (`Version 1 of 3` with prev/next arrows) so regenerating never destroys a better draft.
4. **Source Chips:** Attach clickable source chips per generated line to inspect the original record.
5. **AI Attribution Tint:** Subtle AI tag/tint on generated content until a human edits it.

---

## 6. Empty States, Onboarding, Success & Signature Archetypes (#68–#69, #73)

### Empty States & First-Run Onboarding (#73)
- **4 Distinct Empty Types:** Design separately for (1) First run, (2) No search results, (3) Error, (4) Filtered out.
- Human copy + subtle visual + **1 primary next action** (never just Refresh).
- **Notion Blank-Page Pattern (#73):** Drop the cursor straight into the title on open (no Create button); keep icon/cover/comment chrome hidden until hover; show one pale gray `/` slash-command hint and starter templates that vanish on the first keystroke.
- **Zero-Friction Onboarding:** Ask at most **1 question** before entering the product; show a **3-task checklist with 1 already ticked** (endowed progress); max **1 contextual coach mark** (never >3 tooltips); keep `Skip` in the exact same corner on every step; remember checklist progress across visits.

### Success States
- State specific proof (`"Invoice sent to Northwind Labs, due Oct 12"`), never bare `"Success"`.
- Always provide the next logical action (`View invoice`, `Send another`) — a checkmark with no button is a dead end.
- Match persistence to stakes: `4s` toast for saved setting vs persistent receipt page + email for payment.
- Leave **1 open loop** (`Track payment`, `Share report`, `Invite team`) and reserve celebration/confetti strictly for rare milestones (first invoice paid).

### Signature Product Archetypes
- **Revolut Money Trust (#68):** Balance is the largest type on screen; signed transactions (`-` outgoing, `+` incoming/refunds); dedicated pre-send confirmation repeating recipient + amount + arrival time; explicit `Pending -> Completed` status; 1-tap `Freeze card` right on the card screen.
- **Vercel Calm Dashboard (#69):** Status = tiny dot + 1 word (`Ready`, `Building`) — never color-fill the whole card; show last commit + branch + relative time at a glance; 1 solid `Add New` button + all others ghost; monospace strictly on copyable strings (domains, commit hashes); collapse Visit/Logs/Settings into one card menu.
- **Airbnb Search:** Tap search pill -> full-screen focused sheet; progressive accordion steps (`Where`, `When`, `Who`) folding into 1-line summaries; live result count on the CTA button; bottom floating `Map / List` toggle pill; recent searches & nearby places shown before typing.
- **Raycast Command Palette:** Cached results render immediately and refresh row-by-row under a thin progress hairline; persistent bottom shortcut legend (`Enter`, `Cmd+K`); secondary action palette (`Cmd+K`) listing per-action shortcuts; blurred translucent backdrop preserving context.
- **Stripe Checkout:** Persistent order summary alongside form matching exact button total; instant card brand logo on digit 1; blur-only error validation; Apple Pay / Google Pay positioned above manual card inputs; single column with top-aligned labels.
- **Anti-AI-Slop Login Screen:** Grounded solid surface or split product preview (no floating card on a gradient blob); 1 primary social CTA + text links for alternates (never 3 equal-weight buttons); product name + specific value line (never generic `"Welcome back"`); complete error states (`"Email or password is incorrect"` without leaking which, 5-try lockout, unverified-email resend link); `24px` logo top-left beside brand name (never a `96px` hero logo).

---

## 7. Internationalization (I18N) & RTL Engineering (#72)

- **+30% Expansion Budget:** German (`Save` -> `Speichern`) and Romance languages expand 30%+; short 4-letter labels can become 9+ letters.
- **No Fixed-Width Controls:** Use `min-width` + horizontal padding so the label sets size and design sets the floor (buttons, tabs, table headers).
- **Explicit Wrap / Truncate Policy:** Never default blindly — buttons wrap cleanly, table cells truncate + tooltip, titles wrap to 2 lines then clamp (`line-clamp-2`).
- **Selective RTL Mirroring (`dir="rtl"`):** Mirror layout flow and directional reading icons (back arrows, chevrons, progress direction). **NEVER flip** logos, clocks, media play buttons, or physical-world icons.
- **Locale-Driven Formatting:** Always format dates, decimals, separators, and currencies via the browser/runtime **`Intl` API** (`Intl.NumberFormat`, `Intl.DateTimeFormat`), never hardcoded US formatting.
