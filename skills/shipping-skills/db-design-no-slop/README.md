# `db-design-no-slop`

Reusable relational database design, integrity, indexing, query performance, transaction isolation, cross-engine portability, and migration audit skill for **PostgreSQL, SQLite, MySQL (8.0/8.4), and MariaDB (10.6+/11.x)**.

## Scope Boundary
- **Owns:** Schema design, normal forms (1NF–BCNF), constraints, `utf8mb4` / `InnoDB` / `STRICT` rules, Karwin SQL antipatterns, `EXPLAIN` plan analysis, indexing (including InnoDB clustered PK physics & functional/generated-column indexes), transactions/isolation/deadlocks, cross-engine portability (PostgreSQL, SQLite, MySQL, MariaDB), and Expand–Migrate–Contract online migrations.
- **Delegates (zero duplication):** Payment & subscription lifecycles -> `ship-product-no-slop`; webhook deduplication & distributed race conditions -> `idempotency-no-slop`.

## Directory Layout
- [`SKILL.md`](./SKILL.md) — Core 10-section audit, design, optimization, and migration runbook.
- [`REFERENCES.md`](./REFERENCES.md) — Exclusively the 11 approved references mapped to every rule.
- [`checklists/design-review.md`](./checklists/design-review.md) — Tick-box schema, antipattern, transaction, portability, and migration checklist.
- [`checklists/performance-review.md`](./checklists/performance-review.md) — Tick-box `EXPLAIN`, indexing, pagination, N+1, and measurement checklist.
- [`templates/findings-report.md`](./templates/findings-report.md) — Standardized 4-part output template (Findings table, Prioritized action plan, Migration diffs, Open questions).
- [`examples/01-flawed-schema-to-migration.md`](./examples/01-flawed-schema-to-migration.md) — End-to-end worked example with PostgreSQL, SQLite `STRICT`, and MySQL/MariaDB `InnoDB` equivalents.
