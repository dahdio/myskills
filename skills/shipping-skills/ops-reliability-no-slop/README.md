# `ops-reliability-no-slop`

Reusable production readiness, backup + tested restore drill, graceful shutdown, timeout/pool budget, structured logging, and scheduled-job reliability skill.

## Scope Boundary
- **Owns:** Consistent off-host backups, real fresh-DB restore drills, `SIGTERM` graceful shutdown & background-worker draining, liveness vs. readiness probes, outbound/DB timeout & pool budgets, secret-free structured logging, and cron failure alerting.
- **Delegates (zero duplication):** Schema/migrations -> `db-design-no-slop`; payment lifecycle -> `ship-product-no-slop`; idempotency/outbox -> `idempotency-no-slop`; auth/tenant isolation -> `auth-multitenant-no-slop`; API abuse/rate limits -> `api-abuse-no-slop`.

## Directory Layout
- [`SKILL.md`](./SKILL.md)
- [`REFERENCES.md`](./REFERENCES.md)
- [`checklists/ops-reliability.md`](./checklists/ops-reliability.md)
- [`templates/ops-audit-report.md`](./templates/ops-audit-report.md)
- [`examples/01-backup-restore-and-graceful-shutdown.md`](./examples/01-backup-restore-and-graceful-shutdown.md)
