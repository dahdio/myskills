# `idempotency-no-slop`

Reusable concurrency, deduplication, idempotency-key, ordering, and transactional-outbox skill for **PostgreSQL** and **SQLite**.

## Scope Boundary
- **Owns:** Deduplication (`processed_events` insert-first), single-path business-ID `fulfill()`, outbound & HTTP `Idempotency-Key` recovery points (`400`/`409`/`422`), background worker locks (`FOR UPDATE SKIP LOCKED`, advisory locks, SQLite `BEGIN IMMEDIATE`), Transactional Outbox single-execution of side effects, monotonic event ordering, and **truly parallel 50–100 round tests**.
- **Delegates (zero duplication):** Payment & subscription lifecycle rules -> `ship-product-no-slop`; general schema & index design -> `db-design-no-slop`.

## Directory Layout
- [`SKILL.md`](./SKILL.md) — Core 12-section idempotency, concurrency, ordering, parallel-testing, 5-part output, and guardrails runbook.
- [`REFERENCES.md`](./REFERENCES.md) — Exclusively the 8 approved references mapped to every rule.
- [`checklists/idempotency.md`](./checklists/idempotency.md) — Entry-point, key, constraint, and parallel-proof checklist.
- [`scripts/concurrent-replay`](./scripts/concurrent-replay) — Executable barrier-synced parallel replay + signing + PostgreSQL/SQLite row-count proofer.
- [`templates/idempotency-report.md`](./templates/idempotency-report.md) — Standardized 5-part audit report template.
- [`examples/01-check-then-insert-webhook-race.md`](./examples/01-check-then-insert-webhook-race.md) — Worked example of a check-then-insert race fixed with insert-first + `UNIQUE` + outbox and proved over 50 parallel rounds.
