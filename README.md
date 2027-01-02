# myskills

Personal Antigravity / AI Agent skills library.

## Included Skills (5-Skill Zero-Overlap Architecture — 438 Rules Total)

| Skill | Version | Features / Rules | Path | Owns (Single Source of Truth) |
| :--- | :---: | :---: | :--- | :--- |
| **`localization-skill`** | **`1.3.0`** | **90 features** | [`skills/localization-skill/`](./skills/localization-skill/SKILL.md) | 17-to-200 language registry & Tier A/B/C/D readiness (separate from wave order), Hybrid Detection Model, 4-axis preference separation, translation pipeline & glossary, variant locks, script SERP caps, Neon/Go API contracts, per-language median engagement (#81), 7 verified per-language market ecosystem profiles + completeness validator (#82–#89), and Cross-Language Query-on-English Priority Queue (#90). |
| **`goploraa-growth-strategy-skill`** | **`1.4.0`** | **70 features** | [`skills/goploraa-growth-strategy-skill/`](./skills/goploraa-growth-strategy-skill/SKILL.md) | Evidence & valid-denominator discipline, SWOT/TOWS governance, entity-mismatch CTR sprints, strict release separation, KPI realism, stop/cut rules, market wave rollout order (#61–#62), engagement funnel & 30-session sample floor (#63–#64), browser/search weighted reach, AI/social referral KPIs, affiliate RPM/kill rules, consent sample bias KPIs (#65–#68), single-day traffic cliff triage (#69), and same query-page device parity + non-owner stripped CTR (#70). |
| **`seo-indexing-skill`** | **`1.3.0`** | **109 features** | [`skills/seo-indexing-skill/`](./skills/seo-indexing-skill/SKILL.md) | Canonical ownership, strict HTTP 404/200/503 truth, backend retries, sitemap/robots/OG/schema survival, 7-day Search Console Freeze & Monitoring (91–100), localized bot/query/sitemap smoke gates (101–103), Bing/IndexNow, local search engines (Naver/Yandex/Baidu-blocked), AI crawler/citation, UTM canonical protection (104–107), Internal Link Equity & Orphan Page-1 Guard (#108), and GSC Validation Allowlist, Crawl Velocity & Recrawl-Proof Gate (#109). |
| **`ux-ui-skill`** | **`1.7.0`** | **125 features** | [`skills/ux-ui-skill/`](./skills/ux-ui-skill/SKILL.md) | Design system, responsive ergonomics, media pipelines, Discover + Journal UI (99–110), Product Overrides (#111–#114 Zero Dash), UX Monitoring (#115), Zero-CLS Locale Banner/Undo, 4-Axis Selector & RTL/CJK UI (#116–#118), analytics/consent tracking (#119–#120), secondary browser rendering, local-language equal-reject consent, affiliate trust/no-fake-badges, messaging OG share gates (#121–#124), and Footer/Nav Link Equity Cap (#125). |
| **`goploraa-journal-desk`** | **`3.8.0`** | **44 rules + Mon. 1–10** | [`skills/goploraa-journal-desk/`](./skills/goploraa-journal-desk/SKILL.md) | Multilingual editorial research across 152 countries & 17 language packs, Rule 39 itinerary boxes, Rule 41 UX/Media & Indexing Gate, Rule 42 Reading Quality Gate, Rule 43 Market Profile Briefing Check, Rule 44 AI Overview Single-Fact Zero-Click Filter, Journal Indexing Monitoring (1–10), IndexNow distribution. |

## Shipping Skills (`skills/shipping-skills/`)

Reusable production-readiness engineering skills designed for any codebase:

| Skill | Scope | Path | Owns |
| :--- | :--- | :--- | :--- |
| **`db-design-no-slop`** | PostgreSQL, SQLite, MySQL & MariaDB | [`skills/shipping-skills/db-design-no-slop/`](./skills/shipping-skills/db-design-no-slop/SKILL.md) | Relational schema design (1NF–BCNF, keys, constraints, types, `utf8mb4`/`InnoDB`/`STRICT`), Karwin SQL antipatterns, `EXPLAIN` query/index performance, Kleppmann Ch. 7 transactions/isolation/deadlocks, cross-engine portability, and Ambler & Sadalage Expand–Migrate–Contract online migrations. |
| **`ship-product-no-slop`** | Stripe, Paddle, Lemon Squeezy, M-Pesa Daraja, Selcom, AzamPay, ClickPesa & TRA VFD | [`skills/shipping-skills/ship-product-no-slop/`](./skills/shipping-skills/ship-product-no-slop/SKILL.md) | End-to-end payment & subscription lifecycle verification, failed-renewal grace/dunning safety (Step 3b), customer experience (receipts, TRA EFD/VFD, portal, refunds, disputes), server-side pricing integrity, and OWASP/Twelve-Factor secrets & authorization security. |
| **`idempotency-no-slop`** | PostgreSQL & SQLite | [`skills/shipping-skills/idempotency-no-slop/`](./skills/shipping-skills/idempotency-no-slop/SKILL.md) | Webhook/callback deduplication (`processed_events` insert-first), single-path business-ID `fulfill()`, outbound & HTTP `Idempotency-Key` recovery points (`400`/`409`/`422`), worker locking (`FOR UPDATE SKIP LOCKED`, advisory locks, SQLite `BEGIN IMMEDIATE`), Transactional Outbox, monotonic ordering, and 50–100 round parallel concurrency tests. |
| **`auth-multitenant-no-slop`** | Multi-Tenant SaaS & RBAC | [`skills/shipping-skills/auth-multitenant-no-slop/`](./skills/shipping-skills/auth-multitenant-no-slop/SKILL.md) | Password/PIN hashing & lockouts, secure cookie/JWT/OAuth sessions, session revocation, CSRF, default-deny RBAC, platform-vs-tenant privilege separation, cross-tenant IDOR prevention, PostgreSQL RLS role verification, and negative cross-tenant tests. |
| **`ops-reliability-no-slop`** | Postgres, SQLite, MySQL & Services | [`skills/shipping-skills/ops-reliability-no-slop/`](./skills/shipping-skills/ops-reliability-no-slop/SKILL.md) | Automated consistent off-host backups + mandatory fresh-DB restore drills, `SIGTERM` graceful shutdown & background-worker draining, liveness vs. readiness probes, outbound/DB timeout & pool budgets, secret-free structured logging, and scheduled-job failure alerting. |
| **`offline-sync-no-slop`** | Offline-First PWAs, POS & Mobile | [`skills/shipping-skills/offline-sync-no-slop/`](./skills/shipping-skills/offline-sync-no-slop/SKILL.md) | Durable local queues (IndexedDB/SQLite), enqueue-time `Idempotency-Key` persistence, cross-tab FIFO causal replay, optimistic concurrency (`409`/`412`), safe Service Worker caching & upgrades, and shared-device logout PII/queue isolation. |
| **`api-abuse-no-slop`** | Public & Authenticated HTTP APIs | [`skills/shipping-skills/api-abuse-no-slop/`](./skills/shipping-skills/api-abuse-no-slop/SKILL.md) | Tiered rate limiting (`429` + `Retry-After`) & AI/SMS/WhatsApp cost guards, body/pagination caps, magic-byte file upload & SVG/path-traversal protection, SSRF IP-range blocks, CSV formula neutralization, strict CORS/CSP/security headers, and safe error boundaries. |

## Validation (Zero Duplicate Thresholds)

Run the validators to verify all 5 JSON configs and confirm `0` cross-skill conflicts:
```powershell
python skills/localization-skill/scripts/validate_localization.py
python skills/goploraa-growth-strategy-skill/scripts/validate_growth_strategy.py
```
