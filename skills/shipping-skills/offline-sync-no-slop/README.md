# `offline-sync-no-slop`

Reusable offline-first queue, FIFO causal replay, optimistic concurrency (`409`/`412`), Service Worker cache/version safety, and shared-device logout hygiene skill.

## Scope Boundary
- **Owns:** Durable client queues (IndexedDB/SQLite), enqueue-time `Idempotency-Key` persistence, cross-tab single-flight FIFO replay, `409`/`412` conflict UX, safe Service Worker caching & upgrades, and shared-device logout PII/queue isolation.
- **Delegates (zero duplication):** Server-side deduplication -> `idempotency-no-slop`; payment lifecycle -> `ship-product-no-slop`; server auth/RBAC -> `auth-multitenant-no-slop`.

## Directory Layout
- [`SKILL.md`](./SKILL.md)
- [`REFERENCES.md`](./REFERENCES.md)
- [`checklists/offline-sync.md`](./checklists/offline-sync.md)
- [`templates/offline-audit-report.md`](./templates/offline-audit-report.md)
- [`examples/01-offline-queue-conflict-and-sw-safety.md`](./examples/01-offline-queue-conflict-and-sw-safety.md)
