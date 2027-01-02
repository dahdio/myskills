# Production Ops, Backups & Reliability Checklist (`ops-reliability-no-slop`)

Tick each item only after inspecting code/configs (`file:line`) or executing drills against a disposable local environment.

## 1. Backups & Tested Restores
- [ ] **OP-01:** Automated backups use consistent DB-native mechanisms (`pg_dump`/`pg_basebackup`, SQLite `VACUUM INTO`/Backup API, `mysqldump --single-transaction`—never raw `cp` of live DB files) *(PostgreSQL Ch. 26; SQLite Backup API; MySQL Ch. 9)*.
- [ ] **OP-01:** Backups are stored off-host, encrypted, have documented retention, and fail loudly (`set -euo pipefail`) *(PostgreSQL Ch. 26; Google SRE Ch. 6)*.
- [ ] **OP-02:** Restore script requires explicit confirmation (`--confirm`) and has passed a **real restore drill into a brand-new empty DB** with verified row counts and app smoke checks *(Google SRE Ch. 17)*.
- [ ] RPO, RTO, and retention targets documented (or flagged in Part d—never invented).

## 2. Graceful Shutdown & Background Draining
- [ ] **OP-03:** Server handles `SIGTERM`/`SIGINT`, stops accepting new connections, drains in-flight requests within a bounded timeout, closes DB pools, and exits `0` *(Twelve-Factor IX; Google SRE Ch. 8)*.
- [ ] **OP-04:** Zero untracked fire-and-forget goroutines/promises for critical writes; background workers respect cancellable `context`, catch panics (`recover`), and drain via `WaitGroup` *(Twelve-Factor VIII–IX; Google SRE Ch. 22)*.

## 3. Health Probes, Timeouts & Pools
- [ ] **OP-05:** Readiness check verifies critical DB connectivity with a short timeout and returns HTTP `503` when down; liveness check avoids cascading restarts *(Google SRE Ch. 6 & 22)*.
- [ ] **OP-06:** HTTP server sets read/write/idle timeouts and body limits; zero `http.DefaultClient` / infinite-timeout `fetch` calls; DB pool enforces explicit max/idle/lifetime limits *(Google SRE Ch. 22; PostgreSQL Ch. 20.11)*.

## 4. Logging & Scheduled Job Alerting
- [ ] **OP-07:** Structured JSON logs stream to `stdout`/`stderr` with correlation IDs and **zero** passwords, PINs, cookies, tokens, or DSN credentials *(Twelve-Factor XI; OWASP Logging Cheat Sheet)*.
- [ ] **OP-08:** Backup timers and scheduled jobs log structured status and alert on failure or silent stall *(Google SRE Ch. 6 & 15)*.

## 5. Local Drills Executed
- [ ] Backup -> fresh empty DB restore drill passed.
- [ ] `SIGTERM` during active request drained cleanly and exited `0`.
- [ ] Readiness probe returned `503` within timeout when DB was unreachable.
- [ ] Log redaction scan found `0` secrets/passwords/cookies.
