# Idempotency & Concurrency Audit Report (`idempotency-no-slop`)

> **Audit Metadata (Intake Summary)**
> - **Repository / Path:** `<repo path>`
> - **Audit Date:** `<YYYY-MM-DD>`
> - **Database Engine(s):** `<PostgreSQL X.Y / SQLite X.Y — disposable local test instance only>`
> - **Scope Note:** Payment lifecycle rules -> `ship-product-no-slop`; general schema & index design -> `db-design-no-slop`.
> - **Concurrency Proof Standard:** Sequential replay is NEVER accepted; only barrier-synced parallel runs (50–100 rounds) qualify as `PASS`.

---

## a. Entry Point Table

| Entry Point (`route` / `job` / `file:line`) | Trigger | Business ID | Current Protection | Enforced by DB (`yes` / `no`) | Status |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `<e.g., POST /webhooks/stripe (route.ts:14)>` | Provider webhook | `event.id` + `session.id` | `<e.g., SELECT-then-INSERT>` | `no` | `FAIL` |
| `<e.g., POST /api/checkout (checkout.ts:22)>` | User Pay click | `Idempotency-Key` | `<e.g., React disabled button only>` | `no` | `FAIL` |

---

## b. Confirmed Issues

Repeat for every confirmed race or duplicate vulnerability (ordered `critical` -> `high` -> `medium` -> `low`):

### Issue #1 — `<Short title>`
- **Severity:** `critical` | `high` | `medium` | `low`
- **Rule & Reference:** `<Rule ID — Approved Reference>`
- **Race or duplicate path:** `<Exact interleaving / failure mode showing how 2 concurrent requests or retries create duplicates or roll state backward>`
- **Files and lines:** `<path/to/file:line>`
- **Fix:** `<Database-enforced fix (UNIQUE constraint + INSERT ON CONFLICT / INSERT OR IGNORE / FOR UPDATE SKIP LOCKED / Outbox / monotonic WHERE)>`

```diff
--- a/<path/to/file>
+++ b/<path/to/file>
@@ -1,5 +1,8 @@
- <racy check-then-write code>
+ <insert-first / lock / constraint-enforced code>
```

---

## c. Proposed Migrations Adding Constraints *(Preceded by Duplicate-Finding Queries)*

> **Guardrail:** NEVER auto-delete existing duplicates. Run every pre-flight duplicate query first and obtain a human decision on reconciling any returned rows before applying the `UNIQUE` constraint.

### Pre-Flight Duplicate Audit Queries (Read-Only — Run Before Constraint Migration)
```sql
-- Constraint 1: find existing duplicate business IDs before adding UNIQUE
SELECT <business_id_col>, COUNT(*) AS dup_count, ARRAY_AGG(id) AS row_ids
FROM <table_name>
GROUP BY <business_id_col>
HAVING COUNT(*) > 1;
```

### Constraint Migration Diff (PostgreSQL / SQLite)
```diff
--- /dev/null
+++ b/<path/to/migration.sql>
@@ -0,0 +1,12 @@
+-- UP (Run ONLY after pre-flight duplicate query returns 0 rows)
+CREATE TABLE IF NOT EXISTS processed_events (
+  provider TEXT NOT NULL,
+  event_id TEXT NOT NULL,
+  received_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
+  PRIMARY KEY (provider, event_id)
+);
+
+CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS <uq_name>
+  ON <table_name> (<business_id_col>);
```

---

## d. Parallel Test Results (50–100 Rounds, Truly Concurrent)

| # | Scenario | Rounds Run | Concurrency (`N`) | Expected Counts (per Business ID) | Actual Counts | Result |
| :-: | :--- | :-: | :-: | :--- | :--- | :--- |
| 1 | Same webhook / callback concurrently | `<50–100>` | `<N>` | `1` event, `1` payment/sub, `1` receipt | `<actual>` | `PASS` / `FAIL` / `NOT_VERIFIED` |
| 2 | Webhook + success/status page simultaneously | `<50–100>` | `<N>` | `1` fulfillment, `1` access grant, `1` receipt | `<actual>` | `PASS` / `FAIL` / `NOT_VERIFIED` |
| 3 | Double-click checkout/payment (same `Idempotency-Key`) | `<50–100>` | `<N>` | `1` charge/intent, `0` duplicate rows | `<actual>` | `PASS` / `FAIL` / `NOT_VERIFIED` |
| 4 | Two tabs (distinct keys for same user/resource) | `<50–100>` | `<N>` | `<= 1` active sub / `1` settled bill | `<actual>` | `PASS` / `FAIL` / `NOT_VERIFIED` |
| 5 | Outbound charge retried after timeout (same key) | `<50–100>` | `<N>` | `1` provider charge, `1` local record | `<actual>` | `PASS` / `FAIL` / `NOT_VERIFIED` |
| 6 | Two workers claiming same invoice/job concurrently | `<50–100>` | `<N>` | `1` worker execution, `1` outbox/charge | `<actual>` | `PASS` / `FAIL` / `NOT_VERIFIED` |
| 7 | Late out-of-order event after newer terminal state | `<50–100>` | `<N>` | `0` state rollbacks | `<actual>` | `PASS` / `FAIL` / `NOT_VERIFIED` |

---

## e. Exact Commands Run & Anything Not Verified

```bash
# Exact parallel test / concurrent-replay commands run
<command 1>
<command 2>
```

- **Results:** `<Exact exit codes, round counts, and row-count assertions>`
- **Not Verified (and why):** `<List every scenario or entry point not verified via live parallel test and explain why>`
