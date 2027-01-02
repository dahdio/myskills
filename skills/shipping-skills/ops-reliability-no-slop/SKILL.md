---
name: ops-reliability-no-slop
description: >-
  Audit and verify production operational readiness: automated backups plus real restore
  drills into a fresh database, graceful shutdown and detached-goroutine/job draining,
  liveness vs. readiness probes, outbound and DB timeout/pool budgets, structured logging
  without secrets or PII, cron/scheduler alerting, and safe rollback plans.
---

# Production Ops, Backups & Reliability Skill (`ops-reliability-no-slop`)

Prove that a service survives deploys, crashes, slow upstreams, and database loss **before** customers depend on it. **An untested backup is not a backup**—every backup script must pass a real restore drill into a fresh disposable database.

**Scope boundary:** This skill owns **backups & tested restores, graceful shutdown & background-work draining, health/readiness probes, timeout & connection-pool budgets, structured logging/observability, scheduler monitoring, and release rollback readiness**. Schema/migration design belongs to `db-design-no-slop`; payment lifecycle belongs to `ship-product-no-slop`; idempotency/outbox belongs to `idempotency-no-slop`; auth/tenant isolation belongs to `auth-multitenant-no-slop`; HTTP rate limiting/headers belong to `api-abuse-no-slop`.

**Supporting files:**
- Tick-box audit checklist: [checklists/ops-reliability.md](./checklists/ops-reliability.md)
- Standardized 5-part audit report template: [templates/ops-audit-report.md](./templates/ops-audit-report.md)
- Worked example (untested backup & detached shutdown goroutine -> fix -> restore drill & SIGTERM proof): [examples/01-backup-restore-and-graceful-shutdown.md](./examples/01-backup-restore-and-graceful-shutdown.md)
- Approved references & rule-to-source matrix: [REFERENCES.md](./REFERENCES.md)

---

## 1. When to Use

Load this skill whenever:
- Preparing a service for its first production deploy or moving off a prototype host
- Adding or editing backup/restore scripts, systemd units, Dockerfiles, or CI deploy pipelines
- Adding background workers, cron jobs, external HTTP clients, or DB pool configuration
- Conducting a postmortem after an outage, lost background task, or failed restore

---

## 2. Intake (Read-Only)

Locate and record concrete paths for:
1. **Deploy & runtime configs:** `Dockerfile`, `docker-compose.yml`, `deploy/*.service`, `*.timer`, k8s/Fly/Render/Vercel configs, `main.go` / server entrypoint. *(Ref: Twelve-Factor App IX "Disposability"; Google SRE Book Ch. 8 "Release Engineering".)*
2. **Backup & restore artifacts:** Backup scripts (`backup.sh`, `pg_dump`, SQLite backup API, `mysqldump`), restore scripts, storage destination, encryption, retention, and RPO/RTO targets (flag missing RPO/RTO in Part d—never invent them!). *(Ref: Official PostgreSQL Ch. 26, SQLite Online Backup, MySQL Ch. 9 Docs.)*
3. **Health endpoints, HTTP clients, and DB pools:** `/health`, `/ready`, `http.Client`, `fetch`, `pgx`/`sql.DB`/pool config, `net/http.Server` timeouts. *(Ref: Google SRE Book Ch. 22 "Addressing Cascading Failures".)*
4. **Background goroutines/threads, schedulers, and logging:** Detached `go func()`, `setInterval`, cron timers, logger setup, alert sinks. *(Ref: Twelve-Factor App XI "Logs"; OWASP Logging Cheat Sheet; Google SRE Book Ch. 6.)*

---

## 3. Backups & Mandatory Restore Drills

- **Rule OP-01 — Consistent off-host automated backups with retention & encryption** *(Official PostgreSQL Docs Ch. 26 "Backup and Restore"; Official SQLite Docs "Online Backup API" / `VACUUM INTO`; Official MySQL Docs Ch. 9 "Backup and Recovery")*:
  - **What to check:** Backups run on a verified schedule, use consistent engine mechanisms (`pg_dump`/`pg_basebackup` + WAL archiving for Postgres; `VACUUM INTO` or Online Backup API for SQLite—NEVER raw `cp` of a live WAL SQLite file!; `mysqldump --single-transaction` for InnoDB), are copied **off the primary host**, and have explicit retention and encryption at rest.
  - **How to detect:** Inspect backup scripts, timers, and destinations for local-disk-only storage, raw file copies of live DBs, or missing failure exit codes (`set -euo pipefail`).
  - **Expected result:** Consistent, encrypted, off-host automated backups that fail loudly on error.
- **Rule OP-02 — Proven restore drill into a fresh disposable database** *(Google SRE Book Ch. 17 "Testing for Reliability: Disaster Testing"; Official PostgreSQL/SQLite/MySQL Backup Docs)*:
  - **What to check:** Restore script actually runs cleanly against a brand-new empty local database without manual surgery, restores all tables, constraints, sequences/identities, and row counts, and requires an explicit safety confirmation flag (`--confirm`) before overwriting any target.
  - **How to detect:** Run the backup script on a disposable test DB, then run the restore script into a fresh empty DB and compare table counts + app boot/smoke checks.
  - **Expected result:** Restore exits `0`, restored schema + row counts match 100%, and the app passes `/health` and read/write smoke tests against the restored DB.

---

## 4. Disposability, Graceful Shutdown & Background Draining

- **Rule OP-03 — Signal-driven graceful shutdown (`SIGTERM`/`SIGINT`) with bounded drain** *(The Twelve-Factor App IX "Disposability"; Google SRE Book Ch. 8 & Ch. 22)*:
  - **What to check:** Server traps `SIGTERM` and `SIGINT`, stops accepting new HTTP connections, drains in-flight requests within a bounded timeout (matching systemd `TimeoutStopSec` / container `stop_grace_period`), closes DB pools cleanly, and exits `0`.
  - **How to detect:** Inspect `main.go` / entrypoint for bare `app.Listen(...)` / `http.ListenAndServe(...)` with no signal handler or shutdown timeout.
  - **Expected result:** Sending `SIGTERM` during an in-flight request completes that request cleanly and closes resources before exit.
- **Rule OP-04 — Zero untracked fire-and-forget background tasks (`WaitGroup` / context cancellation)** *(The Twelve-Factor App VIII–IX; Google SRE Book Ch. 22)*:
  - **What to check:** No untracked `go func() { ... }()` or unawaited promises performing critical writes (loyalty, emails, webhooks, analytics) that get silently killed on `SIGTERM` or panic the process (no `recover()`). Background tickers use a cancellable `context.Context` and register with a shutdown `sync.WaitGroup` (or persist work via `idempotency-no-slop` Transactional Outbox).
  - **How to detect:** Grep for `go func(` / `go h.` / detached `Promise` calls without `WaitGroup`, `context`, or `recover()`.
  - **Expected result:** Every background worker respects shutdown context, catches panics without crashing the server, and drains cleanly before process exit.

---

## 5. Health Probes, Timeout Budgets & Pool Limits

- **Rule OP-05 — Distinct liveness vs. readiness checks** *(Google SRE Book Ch. 6 & Ch. 22)*:
  - **What to check:** Liveness probe (`/livez`) checks process health without cascading restarts on temporary DB blips; readiness probe (`/health` / `/readyz`) verifies DB connectivity with a **short bounded timeout** (e.g., 2–3s) and returns HTTP `503` when dependencies are unavailable.
  - **How to detect:** Inspect health routes for missing DB ping timeout, slow full-table queries inside `/health`, or returning `200 OK` when DB is unreachable.
  - **Expected result:** Fast bounded readiness check returns `200` when healthy and `503` when DB/critical dependency is down.
- **Rule OP-06 — Explicit timeouts on EVERY server, outbound HTTP client, and DB pool** *(Google SRE Book Ch. 22 "Addressing Cascading Failures"; Official PostgreSQL Docs Ch. 20.11)*:
  - **What to check:**
    - HTTP server sets explicit `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, `IdleTimeout`, and request body size cap.
    - Every outbound HTTP client (`http.Client`, `fetch` with `AbortSignal.timeout`) sets an explicit timeout—NEVER `http.DefaultClient` (infinite timeout = goroutine/socket exhaustion!).
    - DB pool sets `MaxOpenConns`, `MaxIdleConns`, `ConnMaxLifetime`, `ConnMaxIdleTime`, and query/statement timeouts matching the upstream pooler (e.g., Supavisor/PgBouncer limits).
  - **How to detect:** Grep for `http.DefaultClient`, `http.Get(`, `http.Post(`, `fetch(` without timeout/signal, or `sql.Open` without `SetMaxOpenConns`.
  - **Expected result:** Zero infinite-timeout clients or unbounded DB pools; slow third-party APIs fail fast without starving request workers.

---

## 6. Observability, Safe Logging & Scheduled Job Monitoring

- **Rule OP-07 — Structured logs to `stdout`/`stderr` with zero secrets or sensitive PII** *(The Twelve-Factor App XI "Logs"; OWASP Logging Cheat Sheet)*:
  - **What to check:** App writes structured JSON logs (`timestamp`, `level`, `request_id`, `status`, `latency_ms`, `error`) to `stdout`/`stderr` without mutating local log files unmanaged; logs NEVER contain passwords, PINs, session cookies, `Authorization` headers, DSN passwords, payment tokens, or raw API secrets.
  - **How to detect:** Grep logger calls and HTTP middleware for logged headers, request bodies, DSNs, or env vars.
  - **Expected result:** Clean structured logs with redacted DSNs/credentials and correlation IDs.
- **Rule OP-08 — Failure alerting & dead-man visibility for backups and scheduled jobs** *(Google SRE Book Ch. 6 "Monitoring Distributed Systems" & Ch. 15 "Postmortem Culture")*:
  - **What to check:** Cron jobs, backup timers, and nightly summary/billing schedulers log structured start/finish/count/error telemetry and notify on failure (or expose a last-success timestamp check so silent cron death is detected).
  - **How to detect:** Inspect systemd timers, cron entries, and background loops for swallowed errors (`_ = ...`) or zero failure reporting.
  - **Expected result:** Every scheduled job records last success/failure clearly and surfaces failures to an operator channel.

---

## 7. Prove It — Mandatory Local Reliability Drills (Disposable Local Env Only)

1. **Backup -> Fresh-DB Restore Drill:** Run backup on disposable local DB -> restore into brand-new empty DB -> verify row counts + `/health` `200 OK`.
2. **SIGTERM Graceful Shutdown Drill:** Start server locally -> trigger an in-flight request -> send `SIGTERM` -> verify request completes cleanly and process exits `0` within timeout.
3. **Dependency Outage Readiness Check:** Point readiness probe at unreachable DB -> confirm bounded timeout and HTTP `503`.
4. **Secret-Leak Log Scan:** Exercise login, webhook, and DB startup -> grep stdout/stderr for passwords, cookies, and DSN secrets -> `0` hits.

---

## 8. Output Format (Always Five Parts)

Use [templates/ops-audit-report.md](./templates/ops-audit-report.md):
- **a. Reliability & Ops Readiness Matrix:** Control, Current State, Evidence (`file:line`), Status.
- **b. Confirmed Issues:** Severity, Failure Mode, Rule & Reference, Files and lines, Fix diff.
- **c. Drill Results (Restore Drill, SIGTERM Drain, Readiness `503`, Log Redaction):** Drill, Command, Expected, Actual, Status.
- **d. Remaining Risks & Missing Business Targets (RPO, RTO, Retention, Alert Channel).**
- **e. Exact Commands Run & Anything Not Verified.**

---

## 9. Guardrails (Non-Negotiable)

1. **Never run restore drills, `SIGTERM` kills, or failover tests against production.** Use disposable local instances only.
2. **Never invent RPO, RTO, or backup retention policies.** Flag missing targets in Part d for human sign-off.
3. **Never declare backups "working" without executing a real restore into a fresh empty database.**
4. **Show every script, unit file, or code change as a reviewable diff.** Never deploy or push without approval.
