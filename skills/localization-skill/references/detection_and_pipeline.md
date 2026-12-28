# Language Registry, Hybrid Detection, Translation Pipeline & Quality Gate (Features 1 to 40)

This manual governs **Features 1 to 40** of `localization-skill` (`v1.0.0`).

---

## 1. Locked Hybrid Detection Model (Features 11 to 20)

Root `/` (`https://goploraa.com/`) ALWAYS returns static/ISR `HTTP 200` English HTML with pure canonical `https://goploraa.com/`. Zero server-side redirects ever occur for bots or humans.

| Visitor Scenario on Bare Root `/` | Action | Cookie / Storage Write |
| :--- | :--- | :--- |
| **First visit:** Browser `it` + IP `IT`/`SM`/`VA` *(or Browser `he` + IP `IL`)* | Client `router.replace("/it")` or `"/he"` + **Zero-CLS Floating Undo Bar** (`sessionStorage` flag, zero `?auto=1` query param). **Abort** to Banner Offer if `/api/geo > 400ms` or user already scrolled/clicked. | No permanent cookie yet; permanent `goploraa_locale` written ONLY if user explicitly navigates to a 2nd localized page or clicks manual selector. |
| **Undo click** (`Stay in English`) on Undo Bar | `router.replace("/")` | Permanent `goploraa_locale=en` (`SameSite=Lax`, 1y) — never auto-switches again. |
| **Dismiss (`✕`)** on Banner or Undo Bar | Hide bar for current session | **`sessionStorage` ONLY** — NEVER writes a permanent locale cookie. |
| **Single signal match:** Browser `it` + IP `DE` *(expat/traveler)* OR Browser `en` + IP `IT` | Stay on `/`, show **Zero-CLS Floating Banner Offer** with `[Switch to Italiano]` AND `[Keep English · Show EUR]` | Permanent cookie ONLY on explicit button click. |
| **Manual Language Selector** | Navigate to chosen locale | Permanent `goploraa_locale=<lang>` overrides all future detection. |
| **Search bot, `navigator.webdriver`, internal `goploraa.com` referrer, or any deep link** | **Zero redirect, zero auto-switch** | None. |

### Edge Geo Endpoint Contract (`GET /api/geo` — Feature #20)
- Runs on Vercel Edge Runtime; reads built-in `x-vercel-ip-country` header.
- Returns `{ "country": "IT" }` (2-letter ISO code or `null`) with `Cache-Control: no-store`.
- **Hard Privacy Rule:** Zero IP logging, zero user IDs, zero third-party calls. Called once per session on bare `/` only when no `goploraa_locale` cookie exists.

### 4-Axis User Preference Separation (Feature #19)
Keep `language` (`goploraa_locale`), `currency` (`goploraa_currency`), `origin` (`goploraa_origin`), and `passport` (`goploraa_passport`) strictly independent. Example: an Italian speaker in Germany chooses `language=it`, `currency=EUR`, `origin=germany`, `passport=IT` without colliding or creating query-parameter duplicate URLs.

---

## 2. Translation Pipeline & Quality Gate (Features 21 to 40)

- **Pipeline:** Machine draft (`status = 'draft'`) → glossary & placeholder protection (`prices`, `dates`, `URLs`, airport codes, brand `Goploraa`) → native review (`status = 'reviewed'`) → approval & publish (`status = 'published'`).
- **Incremental Updates (`#26`):** Hash source fields so edits retranslate only changed fields without clobbering reviewed translations.
- **Script-Aware SERP Length Caps (`#39–#40`):**
  - `Latin / Hebrew / Arabic`: Title `<= 60` chars · Meta `<= 155` chars
  - `Korean (Hangul)`: Title `<= 38` chars · Meta `<= 95` chars
  - `Japanese / Traditional Chinese (CJK)`: Title `<= 32` chars · Meta `<= 85` chars
- **Variant Lock Hard Gate (`#35`):** Multi-region languages (`es`, `pt`, `ar`, `zh`, `de`, `fr`) cannot promote to Tier A while `variant_locked: false` in `languages_registry.json`.
- **English Leak Check (`#33`):** Any English template prose or English Neon fallback text inside a non-English URL is a validator HARD FAIL.
