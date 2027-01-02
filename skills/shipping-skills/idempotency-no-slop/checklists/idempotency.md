# Idempotency & Concurrency Checklist (`idempotency-no-slop`)

Use this checklist alongside [SKILL.md](../SKILL.md) and [scripts/concurrent-replay](../scripts/concurrent-replay).
**Hard rules:** (1) Sequential replay never counts as concurrency proof. (2) Application-level `SELECT`-then-`INSERT` never counts as a fix—uniqueness must be enforced by the database.

---

## 0. Entry-Point Inventory (Record Every Money / Access / Messaging Path)
- [ ] Every webhook/callback route listed with its stable business ID and DB constraint *(Hohpe & Woolf, Idempotent Receiver)*.
- [ ] Every user-triggered checkout, charge, refund, and cancel endpoint listed with its `Idempotency-Key` scope and DB constraint *(Brandur Leach; IETF Idempotency-Key Draft)*.
- [ ] Every background job/cron touching invoices, renewals, payouts, or access listed with its lock/claim mechanism *(PostgreSQL Docs `FOR UPDATE SKIP LOCKED` / Advisory Locks; SQLite Docs `BEGIN IMMEDIATE`)*.
- [ ] Every outbound customer message (email, receipt, TRA/tax receipt, WhatsApp/SMS, analytics) listed with its outbox table and `UNIQUE` dedupe key *(Richardson, Transactional Outbox; Hohpe & Woolf, Guaranteed Delivery)*.

## 1. Incoming Events (Webhooks & Mobile Money Callbacks)
- [ ] **I-01:** `processed_events` table exists with `PRIMARY KEY (provider, event_id)` or `UNIQUE (event_id)` *(Hohpe & Woolf; Stripe Docs; PostgreSQL & SQLite Docs)*.
- [ ] **I-02:** Handler claims event **insert-first** (`INSERT ... ON CONFLICT DO NOTHING` on Postgres; `INSERT OR IGNORE` / `ON CONFLICT DO NOTHING` inside `BEGIN IMMEDIATE` on SQLite) in the **same transaction** as the business state mutation *(PostgreSQL Docs; SQLite Docs; Kleppmann Ch. 7 & 11)*.
- [ ] **I-02:** Zero `SELECT`-then-`INSERT` checks remain; unprocessable poison events route to a dead-letter table/channel instead of infinite retries *(Hohpe & Woolf, Dead Letter Channel)*.

## 2. Single-Path Fulfillment
- [ ] **I-03:** One `fulfill(businessId)` function handles fulfillment across webhook, success page, and reconciliation retries *(Kleppmann Ch. 11)*.
- [ ] **I-03:** Target fulfillment/payment/subscription table has a DB `UNIQUE` constraint on the stable business ID (`checkout_session_id`, `invoice_id`, `external_ref` / `provider_tx_id`) *(PostgreSQL & SQLite Docs)*.

## 3. Outbound Provider Calls
- [ ] **I-04:** Every outbound charge, checkout, refund, cancel, and mobile-money push generates a deterministic idempotency key from the business operation *(Stripe Docs; IETF Draft)*.
- [ ] **I-04:** The idempotency key is persisted to the DB **before** the outbound HTTP request (recovery point) and reused verbatim on retry after timeout—never regenerated inside a retry loop *(Brandur Leach; Stripe Docs)*.

## 4. User-Triggered Duplicates
- [ ] **I-05:** Mutating money/access endpoints enforce DB-backed `Idempotency-Key` with request fingerprinting: `400` malformed/missing (when required), `409 Conflict` when in-flight, `422 Unprocessable Content` on payload mismatch, cached replay when completed *(IETF Draft; Brandur Leach)*.
- [ ] **I-05:** Two browser tabs with distinct keys cannot create two simultaneous active subscriptions or two settled bills (enforced via DB partial unique index, e.g., `UNIQUE (tenant_id) WHERE status IN ('trialing','active','past_due')`) *(PostgreSQL & SQLite Docs)*.

## 5. Background Jobs & Workers
- [ ] **I-06:** Queue/invoice workers use PostgreSQL `FOR UPDATE SKIP LOCKED`, `pg_try_advisory_xact_lock`, or SQLite `BEGIN IMMEDIATE` atomic claim `UPDATE` + `UNIQUE` active job constraint *(PostgreSQL Docs; SQLite Docs; Kleppmann Ch. 7)*.
- [ ] **I-06:** Every worker re-reads current invoice/payment state after acquiring the lock and before executing *(Kleppmann Ch. 7)*.

## 6. Side Effects (Transactional Outbox)
- [ ] **I-07:** Emails, receipts, fiscal receipts, WhatsApp messages, and analytics events are inserted into an `outbox_events` table with `UNIQUE (dedupe_key)` inside the **same DB transaction** as the state mutation *(Richardson, Transactional Outbox)*.
- [ ] **I-07:** Outbox relay delivers once, retries with backoff, and quarantines permanent failures to dead-letter status *(Hohpe & Woolf, Guaranteed Delivery & Dead Letter Channel)*.

## 7. Ordering (Monotonic State Machine)
- [ ] **I-08:** State updates guard against late out-of-order events using timestamp/version predicates (`WHERE last_event_at IS NULL OR last_event_at <= $ts`) or terminal-state guards (`WHERE status = 'pending'`) and/or provider object re-fetch *(Stripe Docs; Kleppmann Ch. 5, 9, 11)*.

## 8. Parallel Proof (50 to 100 Rounds — Disposable / Test Mode Only)
- [ ] Scenario 1: Same signed webhook fired N times concurrently (50–100 rounds) -> 1 event, 1 payment/sub, 1 receipt.
- [ ] Scenario 2: Webhook + success/status page fired simultaneously (50–100 rounds) -> 1 fulfillment.
- [ ] Scenario 3: Double-click checkout/payment with same `Idempotency-Key` concurrently (50–100 rounds) -> 1 charge.
- [ ] Scenario 4: Two tabs with distinct keys for same user/resource concurrently (50–100 rounds) -> ≤1 active subscription / settled bill.
- [ ] Scenario 5: Outbound charge retried after simulated timeout with same stored key (50–100 rounds) -> 1 provider charge.
- [ ] Scenario 6: Two workers claiming same invoice/job concurrently (50–100 rounds) -> 1 execution.
- [ ] Scenario 7: Late older event after newer terminal state (50–100 rounds) -> 0 rollbacks.
- [ ] Pre-flight duplicate-finding queries written before every new `UNIQUE` migration; zero production mutations; zero automatic deletion of existing duplicates.
