---
name: idempotency-no-slop
description: >-
  Audit and harden every operation touching money, paid access, or customer messages so
  it is safe to run twice and safe to run twice at the exact same moment. Finds
  check-then-write races and missing database-enforced idempotency on PostgreSQL and
  SQLite, fixes them with DB constraints, insert-first claims, row/advisory locks, and
  transactional outboxes, and proves safety with truly parallel 50-to-100-round tests.
---

# Idempotency, Concurrency & Single-Execution Skill (`idempotency-no-slop`)

Prove that every code path touching **money, paid access, or customer messages** executes its effect **at most once**—even when retried, replayed, double-clicked, or delivered simultaneously across multiple threads, tabs, or workers—on **PostgreSQL** and **SQLite**.

**Two non-negotiable engineering truths:**
1. **A sequential replay that passes is NEVER accepted as proof of concurrency safety.** Calling a webhook twice in a `for` loop does not exercise simultaneous transactions; only truly parallel execution across 50 to 100 rounds proves race safety. *(Ref: Kleppmann, Ch. 7 "Transactions: Race Conditions & Write Skew".)*
2. **Application-level "if not exists then insert" (`SELECT`-then-`INSERT`) checks NEVER count as a fix.** Two concurrent requests both observe "not exists" and both insert. Uniqueness MUST be enforced by a database `UNIQUE` constraint or unique index. *(Ref: Kleppmann, Ch. 7 & Ch. 11; Official PostgreSQL Docs "Unique Constraints"; Official SQLite Docs "UNIQUE Constraints".)*

**Scope boundary:** This skill owns **deduplication, idempotency keys, concurrency, ordering, and single-execution of side effects**. Payment/subscription lifecycle rules (grace periods, renewals, refunds) belong to `ship-product-no-slop`; general schema and index design belong to `db-design-no-slop` (invoke those skills instead of duplicating them here).

**Supporting files:**
- Entry-point, key & constraint tick-box checklist: [checklists/idempotency.md](./checklists/idempotency.md)
- Truly parallel HTTP/webhook replay & row-count script: [scripts/concurrent-replay](./scripts/concurrent-replay)
- Standardized 5-part report template: [templates/idempotency-report.md](./templates/idempotency-report.md)
- Worked example (check-then-insert webhook race -> insert-first fix -> 50-round parallel proof): [examples/01-check-then-insert-webhook-race.md](./examples/01-check-then-insert-webhook-race.md)
- Approved references & rule-to-source matrix: [REFERENCES.md](./REFERENCES.md)

---

## 1. When to Use

Load this skill whenever building, auditing, or fixing:
- Any **webhook or mobile-money callback handler**
- Any **checkout, charge, payment, refund, or cancel endpoint**
- Any **background worker or cron job** that charges, renews, reconciles, or grants/revokes access
- Any **code that sends customer messages or receipts** (emails, invoices, fiscal receipts, WhatsApp/SMS notifications, analytics events)

---

## 2. Intake (Read-Only)

Inventory **every** entry point in the repository that mutates money, entitlements/access, or sends an external customer message. For each entry point, record in **Part a**:
1. **Entry point** (`HTTP route`, `webhook`, `cron/worker`, `RPC/domain function`, `file:line`)
2. **Trigger** (user click, provider webhook, callback, redirect/success page, background scheduler)
3. **Stable business ID** it acts on (e.g., `event_id`, `checkout_session_id`, `invoice_id`, `external_ref` / `provider_tx_id`, `order_id`, `visit_id`)
4. **Current duplicate protection** (none, `SELECT`-then-`INSERT`, in-memory map/cache, `UNIQUE` constraint + `ON CONFLICT`, row/advisory lock, outbox)
5. **Enforced by DB (`yes` or `no`)** — only `yes` if a database `UNIQUE` constraint/index or lock enforces single execution atomically.

*(Refs: Hohpe & Woolf, "Idempotent Receiver"; Brandur Leach, "Designing robust and predictable APIs with idempotency"; Kleppmann, Ch. 11.)*

---

## 3. Incoming Events (Webhooks & Mobile Money Callbacks)

- **Rule I-01 — `processed_events` table with `UNIQUE` provider event ID** *(Hohpe & Woolf, "Idempotent Receiver"; Stripe Docs "Webhooks: Handle duplicate events"; Official PostgreSQL Docs "Unique Constraints"; Official SQLite Docs "UNIQUE Constraints")*:
  - **What to check:** Every webhook/callback receiver persists received event IDs in a dedicated `processed_events` table with a `UNIQUE` constraint on `(provider, event_id)` (or `event_id PRIMARY KEY`).
  - **How to detect:** Inspect webhook handlers for missing `processed_events` storage or in-memory-only `Set`/Redis deduplication that loses state on restart/eviction.
  - **Correct result:** Database schema enforces `PRIMARY KEY (provider, event_id)` (or `UNIQUE (event_id)`).
- **Rule I-02 — Insert-first claim inside the SAME transaction as state effects (`SELECT`-then-`INSERT` is a bug)** *(Official PostgreSQL Docs "INSERT ... ON CONFLICT"; Official SQLite Docs "INSERT OR IGNORE" & "UPSERT"; Kleppmann, Ch. 7 & Ch. 11)*:
  - **What to check:** The handler opens a database transaction (`BEGIN` on PostgreSQL; `BEGIN IMMEDIATE` on SQLite), claims the event **first** via atomic insert:
    - **PostgreSQL:** `INSERT INTO processed_events (provider, event_id, received_at) VALUES ($1, $2, NOW()) ON CONFLICT (provider, event_id) DO NOTHING RETURNING event_id`
    - **SQLite:** `INSERT OR IGNORE INTO processed_events (provider, event_id, received_at) VALUES (?, ?, ...)` (or `INSERT ... ON CONFLICT (provider, event_id) DO NOTHING` on SQLite >= 3.24.0) followed by checking `changes()` / `RowsAffected()`.
    If `0` rows were inserted, commit/return HTTP `200` immediately without applying effects. If `1` row was inserted, apply the business state change **inside the exact same transaction**, then `COMMIT` (if business logic fails transiently, `ROLLBACK` releases the claim so the provider can safely retry; poison events route to a Dead Letter Channel).
  - **How to detect:** Search webhook handlers for `SELECT ... FROM processed_events WHERE event_id = ?` followed by `INSERT`, or inserting into `processed_events` in a separate transaction *after* granting access.
  - **Correct result:** Single atomic transaction claims the event insert-first and applies state changes; zero `SELECT`-then-`INSERT` check-before-write races; unprocessable messages record to a dead-letter table/queue *(Hohpe & Woolf, "Dead Letter Channel")*.

---

## 4. Fulfillment (Single Business-Keyed Entry Point)

- **Rule I-03 — One `fulfill()` keyed on a stable business ID with DB `UNIQUE` protection** *(Kleppmann, Ch. 11 "Idempotence & End-to-End Idempotence"; Stripe Docs "Webhooks: Duplicate Events"; Official PostgreSQL & SQLite Docs "UNIQUE Constraints")*:
  - **What to check:** Even if a provider emits two *different* webhook event IDs for the same purchase (or the success page, a reconciliation poll, and a webhook arrive simultaneously), all callers converge on **one** `fulfill(businessId)` function whose target table has a DB `UNIQUE` constraint on the stable business ID (`checkout_session_id`, `invoice_id`, `external_ref` / `provider_tx_id`).
  - **How to detect:** Find fulfillment logic duplicated across `/success`, `/webhooks`, and reconciliation jobs, or missing `UNIQUE` constraints on `fulfillments(business_id)` / `payments(provider, provider_ref)` / `subscriptions(provider_subscription_id)`.
  - **Correct result:** `fulfill()` performs `INSERT ... ON CONFLICT (business_id) DO NOTHING` (or `INSERT OR IGNORE` on SQLite) inside a transaction; when webhook, success page, and retry call `fulfill()` at the exact same millisecond, exactly one inserts and wins, and all others return the existing fulfilled record cleanly.

---

## 5. Outbound Calls (Create Checkout, Charge, Refund, Cancel)

- **Rule I-04 — Deterministic stored `Idempotency-Key` reused on timeout retry** *(Stripe Docs "Idempotent requests"; Brandur Leach, "Designing robust and predictable APIs with idempotency"; IETF Draft "The Idempotency-Key HTTP Header Field")*:
  - **What to check:** Every mutating outbound provider call (creating a checkout session, charging an invoice, issuing a refund, cancelling a subscription, initiating a mobile-money push) derives a deterministic idempotency key from the stable business operation (e.g., `refund:<bill_id>:<refund_attempt_id>`, `charge:<invoice_id>`, `push:<intent_id>`), **persists that key alongside the local operation row BEFORE making the HTTP call**, sends it in the provider's header/field (`Idempotency-Key` for Stripe; unique `externalRef`/`orderReference`/`order_id` for mobile money), and **reuses the exact same stored key** when retrying after a network timeout or `5xx`.
  - **How to detect:** Search outbound provider SDK/HTTP calls for missing `Idempotency-Key` options, keys generated freshly inside a retry loop (`uuid.New()` inside retry = **BUG**, creates duplicate charges on timeout!), or keys never saved before the network call.
  - **Correct result:** Key is persisted before the first network attempt (Brandur Leach "recovery point"), sent on attempt 1, and reused verbatim on every retry of that operation; new distinct business operations generate a new key.

---

## 6. User-Triggered Duplicates (Double-Click, Two Tabs, Back & Resubmit)

- **Rule I-05 — Server-enforced HTTP `Idempotency-Key` with request fingerprinting & recovery points** *(IETF Draft "The Idempotency-Key HTTP Header Field"; Brandur Leach, "Designing robust and predictable APIs with idempotency"; Official PostgreSQL & SQLite Docs)*:
  - **What to check:** Every user-triggered money or subscription write endpoint (`POST /checkout`, `POST /pay`, `POST /refund`, `POST /cancel`) requires/accepts an `Idempotency-Key` (or client key) scoped by `(actor/tenant, endpoint, idempotency_key)` with a DB `UNIQUE` constraint:
    1. **Lock/claim phase:** Atomically insert `(scope, key, request_fingerprint, status='processing')` via `INSERT ... ON CONFLICT DO NOTHING`.
    2. **Concurrent in-flight collision:** If another identical key is currently `processing`, return **`409 Conflict`** (never run a second charge in parallel!).
    3. **Fingerprint mismatch:** If the key was previously used with a **different** request payload/parameters, return **`422 Unprocessable Content`** (or `400` per Stripe convention).
    4. **Completed replay:** If `status='completed'` and fingerprint matches, return the stored original status code & JSON response verbatim without re-executing business logic.
    5. **Subscription uniqueness guard:** Back active subscriptions per customer/plan with a database partial unique index (`CREATE UNIQUE INDEX ... ON subscriptions (tenant_id) WHERE status IN ('trialing', 'active', 'past_due')`) so two tabs starting separate checkouts with two different idempotency keys still cannot persist two simultaneous active subscriptions! *(Note: PostgreSQL & SQLite both support partial unique indexes.)*
  - **How to detect:** Check if double-clicking Pay or submitting from two browser tabs creates two open checkouts, two payments, or two active subscriptions; check if duplicate key handling only lives in React button `disabled={loading}` state (bypassed by two tabs or browser Back).
  - **Correct result:** Frontend disables double-clicks for UX, AND backend enforces single-execution via DB-backed idempotency keys (`409` on in-flight, `422` on payload mismatch, cached replay on completed) plus DB uniqueness on active entitlements.

---

## 7. Background Jobs & Workers

- **Rule I-06 — Single-worker lease/lock per invoice or payment + fresh state re-read** *(Official PostgreSQL Docs "Explicit Locking: FOR UPDATE / SKIP LOCKED" & "Advisory Locks"; Official SQLite Docs "Transactions: BEGIN IMMEDIATE"; Kleppmann, Ch. 7)*:
  - **What to check:** When multiple worker instances or overlapping cron ticks run simultaneously, only **one** worker can claim and process a given invoice, payment, or retry job at a time:
    - **PostgreSQL queue claim:** `SELECT id FROM jobs WHERE status = 'queued' AND run_at <= NOW() ORDER BY run_at LIMIT 1 FOR UPDATE SKIP LOCKED` (marking `status = 'processing', locked_at = NOW()` in the same tx), OR `SELECT pg_try_advisory_xact_lock(hashtext('invoice:' || $1))` inside the job transaction, OR a `UNIQUE` partial index on active jobs per `(job_type, business_id) WHERE status IN ('queued', 'processing')`.
    - **SQLite queue claim:** Open `BEGIN IMMEDIATE` transaction (with `PRAGMA busy_timeout`), claim via `UPDATE jobs SET status = 'processing', worker_id = ? WHERE id = (SELECT id FROM jobs WHERE status = 'queued' AND run_at <= ? LIMIT 1) RETURNING id` (or `changes() == 1`).
    - **Fresh state check:** Immediately after acquiring the lock/claim, re-read the authoritative invoice/payment state before acting (skipping if already paid, voided, or cancelled).
  - **How to detect:** Inspect cron jobs and worker loops for plain `SELECT ... FROM jobs WHERE status = 'queued'` without `FOR UPDATE SKIP LOCKED` / atomic claim `UPDATE`, or missing lock around per-invoice processing.
  - **Correct result:** Two workers waking up on the exact same millisecond never process the same invoice or payment concurrently; one claims it and the other skips cleanly.

---

## 8. Side Effects (Transactional Outbox & Guaranteed Single Delivery)

- **Rule I-07 — Transactional Outbox for emails, receipts, fiscal receipts, WhatsApp & analytics** *(Chris Richardson, "Microservices Patterns: Transactional Outbox Pattern"; Hohpe & Woolf, "Guaranteed Delivery" & "Dead Letter Channel")*:
  - **What to check:** External side effects (payment receipts, dunning emails, TRA fiscal receipt dispatches, WhatsApp/SMS notifications, webhooks, analytics) are **NOT** fired via fire-and-forget goroutines/promises outside DB transactions or directly inside an open DB transaction (which breaks atomicity on crash or sends duplicates on retry). Instead, insert an outbox row with a **`UNIQUE` business `dedupe_key`** (e.g., `receipt:<invoice_id>`, `wa_alert:<event_type>:<entity_id>`) into an `outbox_events` table **inside the exact same DB transaction** as the money/access mutation. A separate relay worker claims pending outbox rows (`FOR UPDATE SKIP LOCKED` on Postgres / `BEGIN IMMEDIATE` atomic claim on SQLite), delivers once, records `sent_at`, retries with backoff on transient failure, and moves permanently failing items to a dead-letter state (`status = 'dead_letter'`) after max attempts.
  - **How to detect:** Search for `go func() { sendEmail... }`, `await sendReceipt()` after `tx.Commit()` without an outbox table, or `sendEmail()` called directly inside a webhook handler with no DB `UNIQUE` dedupe key on outbound dispatches.
  - **Correct result:** State change and outbox row commit atomically; crashing right after commit never loses the receipt; replaying the trigger never inserts a second outbox row (`UNIQUE (dedupe_key)`).

---

## 9. Event Ordering (Monotonic State Transitions)

- **Rule I-08 — Monotonic state machine preventing late out-of-order rollbacks** *(Stripe Docs "Webhooks: Order of events"; Kleppmann, Ch. 5, Ch. 9 & Ch. 11 "Ordering"; Official PostgreSQL & SQLite Docs)*:
  - **What to check:** Webhooks and async callbacks frequently arrive out of order (e.g., `customer.subscription.deleted` or `paid` arrives *before* an earlier `customer.subscription.updated` or `pending` callback). State updates MUST enforce monotonicity via:
    1. **Timestamp / version guard in SQL `WHERE`:** `UPDATE subscriptions SET status = $1, last_event_at = $2 WHERE id = $3 AND (last_event_at IS NULL OR last_event_at <= $2)` (or monotonic `version` / state-rank guard ensuring terminal states like `paid` / `refunded` / `canceled` are never rolled back to `pending` / `active`), **AND/OR**
    2. **Authoritative object re-fetch:** Fetch the current object directly from the provider API before applying ambiguous out-of-order updates (Stripe Docs recommended pattern).
  - **How to detect:** Inspect webhook/callback `UPDATE` statements for unconditional `SET status = $1 WHERE id = $2` with no `last_event_at`, `version`, or `AND status = 'pending'` state-transition guard.
  - **Correct result:** Replaying an older `pending`/`past_due`/`updated` event after a newer `paid`/`active`/`deleted` event changes `0` rows and leaves the newer state intact.

---

## 10. Proving It — Parallel Tests Only (50 to 100 Rounds)

**Reminder: A sequential replay NEVER proves concurrency safety.** Use [scripts/concurrent-replay](./scripts/concurrent-replay) (or `xargs -P`, `hey`, `k6`, or Go goroutines synced with a start barrier `chan struct{}` / `sync.WaitGroup`) to fire `N >= 2` simultaneous requests at the exact same instant, repeated for **50 to 100 rounds** against a disposable local PostgreSQL or SQLite test database (or test-mode/sandbox harness).

Required 7 parallel scenarios (each repeated **50–100 rounds**, asserting exact DB row counts after every round):
1. **Same webhook / callback twice concurrently:** Fire N simultaneous signed copies of the exact same event ID -> **1** `processed_events` row, **1** payment/subscription, **1** access grant, **1** outbox receipt.
2. **Webhook and success page at the same moment:** Fire signed webhook + `/success` (or status-check/fulfill) simultaneously -> **1** fulfillment, **1** access grant, **1** receipt.
3. **Double-click checkout / payment:** Fire N simultaneous `POST` requests with the **same** `Idempotency-Key` -> **1** charge/intent created, **0** duplicate rows (others receive `409` or identical replayed response).
4. **Two browser tabs (distinct keys for same user/resource):** Fire 2 simultaneous checkout/subscribe requests with **different** idempotency keys for the same user/visit/plan -> DB partial unique index ensures at most **1** active subscription / **1** settled bill.
5. **Outbound charge retried after simulated timeout with the same key:** Simulate provider timeout after server accepted attempt 1, retry with the **same stored `Idempotency-Key`** -> **1** provider charge, **1** local record.
6. **Two workers picking up the same invoice/job concurrently:** Launch 2+ workers simultaneously against the same queued invoice/outbox row -> **1** worker claims & executes, **1** charge/send, **0** duplicates.
7. **Late out-of-order event:** Deliver newer terminal event (`paid` / `deleted`), then deliver older event (`pending` / earlier `updated` timestamp) -> **0** rollback; state stays at newer terminal state.

---

## 11. Output Format (Mandatory — Always All Five Parts)

Use [templates/idempotency-report.md](./templates/idempotency-report.md) verbatim. Every audit MUST output all five parts backed by concrete `file:line`, SQL, and parallel-test evidence:

- **a. Entry Point Table:** Columns `Entry point`, `Business ID`, `Current protection`, `Enforced by DB (yes/no)`, `Status`.
- **b. Confirmed Issues:** Every issue with `Severity`, `Race or duplicate path`, `Rule & Reference`, `Files and lines`, and `Fix`.
- **c. Proposed Migrations Adding Constraints:** Every constraint migration MUST be preceded by a read-only SQL query that finds and reports existing duplicates (never auto-deleting duplicates!).
- **d. Parallel Test Results:** Table of `Scenario`, `Rounds run` (50–100), `Concurrency (N)`, `Expected counts`, `Actual counts`, `Result`.
- **e. Exact Commands Run & Anything Not Verified:** Verbatim commands, exit codes, and explicit listing of any scenario not verified live (and why).

---

## 12. Guardrails (Non-Negotiable)

1. **Test mode, sandbox, and disposable local databases ONLY.** Never run parallel replay scripts, migrations, or destructive tests against production.
2. **Never delete existing duplicate records automatically.** Report existing duplicates via pre-flight queries for a human business decision (which row to keep, whether to refund/credit) before adding a `UNIQUE` constraint.
3. **Never accept sequential replay as concurrency proof.** Always run truly parallel requests (barrier-synced goroutines, `concurrent-replay`, `xargs -P`, `hey`, `k6`) across 50–100 rounds.
4. **Never treat `SELECT`-then-`INSERT` as a fix.** Every guarantee must be enforced by a DB `UNIQUE` constraint/index, `ON CONFLICT` / `INSERT OR IGNORE`, or DB lock (`FOR UPDATE SKIP LOCKED`, `pg_try_advisory_xact_lock`, SQLite `BEGIN IMMEDIATE`).
5. **Show every code or schema change as a reviewable diff.** Never push, migrate, or deploy without explicit user approval.
